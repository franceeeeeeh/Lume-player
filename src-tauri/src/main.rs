#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]
mod desk;
use std::{fs, path::PathBuf, process::Command};
use tauri::{Emitter, Manager};
mod menu;
#[tauri::command]
fn versions() -> (&'static str, &'static str) {
    (env!("CARGO_PKG_VERSION"), tauri::VERSION)
}

#[tauri::command]
async fn select<R: tauri::Runtime>(
    app: tauri::AppHandle<R>,
    folder: bool,
    base: String,
) -> Result<String, String> {
    let mut dialog = rfd::AsyncFileDialog::new();
    if !base.is_empty() {
        dialog = dialog.set_directory(base);
    }
    let chosen = if folder {
        dialog.pick_folder().await
    } else {
        dialog.add_filter("Lume", &["lume"]).pick_file().await
    };
    let path = chosen
        .map(|p| p.path().to_string_lossy().into_owned())
        .unwrap_or_default();
    if folder && !path.is_empty() {
        desk::grant(&app, &path)?
    } else if !path.is_empty() {
        app.state::<desk::Access>().allow(&path)?
    }
    Ok(path)
}

#[tauri::command]
async fn engine(
    access: tauri::State<'_, desk::Access>,
    root: tauri::State<'_, PathBuf>,
    op: String,
    path: String,
    backend: String,
    options: Option<(u8, bool, u8, bool)>,
) -> Result<String, String> {
    if !matches!(op.as_str(), "check" | "inspect" | "play" | "signal" | "bench")
        || !matches!(backend.as_str(), "auto" | "cpu" | "gl")
    {
        return Err("Operazione non valida".into());
    }
    let diagnostic = matches!(op.as_str(), "check" | "bench");
    if op == "signal" {
        if !matches!(path.as_str(), "builtin:signal" | "builtin:gridline" | "builtin:drift") { return Err("Operazione non valida".into()); }
    } else if !diagnostic {
        access.check(&path)?;
    }
    let epoch = EPOCH.load(Ordering::SeqCst);
    let root = root.inner().clone();
    tauri::async_runtime::spawn_blocking(move || {
        eprintln!("Lume runner {}", op);
        let mut cmd = Command::new(root.join("engine/runner"));
        cmd.env("LUME_LANG",if ENGLISH.load(Ordering::SeqCst){"en"}else{"it"});
        cmd.current_dir(&root).args([&op, &path, &backend]);
        if op == "play" || op == "signal" {
            let (start, full, fps, hints) = options.unwrap_or((1, true, 60, true));
            if (op == "signal" && start > 6) || !(1..=40).contains(&start) || !matches!(fps, 30 | 60) {
                return Err("Parametri non validi".into());
            }
            cmd.args([
                start.to_string(),
                u8::from(full).to_string(),
                fps.to_string(),
                u8::from(hints).to_string(),
            ]);
        }
        let output = if diagnostic {
            collect(cmd, epoch, Duration::from_secs(15))?
        } else {
            cmd.output().map_err(|e| e.to_string())?
        };
        if !output.status.success() {
            return Err(String::from_utf8_lossy(&output.stderr)
                .lines()
                .last()
                .unwrap_or("Controlla il documento o prova CPU")
                .chars()
                .take(180)
                .collect::<String>());
        }
        Ok(String::from_utf8_lossy(&output.stdout).trim().to_string())
    })
    .await
    .map_err(|e| e.to_string())?
}
use std::{
    process::Stdio,
    sync::{
        atomic::{AtomicUsize, Ordering},
        Mutex,
    },
    time::{Duration, Instant},
};
static EPOCH: AtomicUsize = AtomicUsize::new(0);
static OPEN: Mutex<Vec<String>> = Mutex::new(Vec::new());

#[tauri::command]
fn cancel() {
    EPOCH.fetch_add(1, Ordering::SeqCst);
}
#[tauri::command]
fn incoming() -> Vec<String> {
    std::mem::take(&mut *OPEN.lock().unwrap())
}

fn file(path: &str) -> Result<(PathBuf, fs::Metadata), String> {
    let f = PathBuf::from(path);
    let m = fs::symlink_metadata(&f).map_err(|e| match e.kind() {std::io::ErrorKind::NotFound=>"File non trovato nel percorso salvato. Usa Apri per selezionare il documento nella nuova posizione.",std::io::ErrorKind::PermissionDenied=>"Accesso negato. Controlla i permessi del documento.",_=>"Documento non disponibile"})?;
    #[cfg(unix)]
    {
        use std::os::unix::fs::MetadataExt;
        if m.nlink() != 1 {
            return Err("Collegamento non ammesso".into());
        }
    }
    if !f.is_absolute()
        || fs::canonicalize(&f).ok().as_ref() != Some(&f)
        || !m.is_file()
        || m.len() > 65536
        || !path.to_lowercase().ends_with(".lume")
    {
        return Err("File non valido".into());
    }
    Ok((f, m))
}

#[tauri::command]
fn details(
    access: tauri::State<'_, desk::Access>,
    path: String,
    reveal: bool,
) -> Result<(u64, u64), String> {
    access.check(&path)?;
    let (f, m) = file(&path)?;
    if reveal {
        #[cfg(target_os = "macos")]
        let child = Command::new("/usr/bin/open").arg("-R").arg(f).spawn();
        #[cfg(target_os = "windows")]
        let child = Command::new("explorer.exe").arg("/select,").arg(f).spawn();
        #[cfg(target_os = "linux")]
        let child = Command::new("/usr/bin/xdg-open")
            .arg(f.parent().unwrap())
            .spawn();
        let mut c = child.map_err(|e| e.to_string())?;
        std::thread::spawn(move || {
            let _ = c.wait();
        });
    }
    Ok((
        m.len(),
        m.modified()
            .ok()
            .and_then(|t| t.duration_since(std::time::UNIX_EPOCH).ok())
            .map_or(0, |d| d.as_secs()),
    ))
}

fn collect(
    mut cmd: Command,
    epoch: usize,
    limit: Duration,
) -> Result<std::process::Output, String> {
    #[cfg(unix)]
    {
        use std::os::unix::process::CommandExt;
        cmd.process_group(0);
    }
    let start = Instant::now();
    let mut child = cmd
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .map_err(|e| e.to_string())?;
    loop {
        if child.try_wait().map_err(|e| e.to_string())?.is_some() {
            return child.wait_with_output().map_err(|e| e.to_string());
        }
        let stopped = epoch != EPOCH.load(Ordering::SeqCst);
        if stopped || start.elapsed() > limit {
            #[cfg(unix)]
            {
                extern "C" {
                    fn kill(pid: i32, sig: i32) -> i32;
                }
                // The freshly spawned runner owns a dedicated process group, including its frozen child.
                unsafe {
                    kill(-(child.id() as i32), 9);
                }
            }
            let _ = child.kill();
            let _ = child.wait();
            return Err(if stopped {
                "Verifica annullata"
            } else {
                "Tempo massimo superato"
            }
            .into());
        }
        std::thread::sleep(Duration::from_millis(30));
    }
}

static ENGLISH:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(true);
#[tauri::command]
fn language(app:tauri::AppHandle,english:bool)->Result<(),String>{
    app.set_menu(menu::localized(&app,english).map_err(|e|e.to_string())?).map_err(|e|e.to_string())?;
    ENGLISH.store(english,Ordering::SeqCst);
    Ok(())
}
fn main() {
    desk::START.set(Instant::now()).unwrap();
    #[cfg(not(target_os = "macos"))]
    for arg in std::env::args().skip(1) {
        if file(&arg).is_ok() {
            OPEN.lock().unwrap().push(arg);
        }
    }

    tauri::Builder::default()
        .plugin(tauri_plugin_updater::Builder::new().build())
        .menu(menu::build)
        .on_menu_event(|app, event| {
            let id = event.id().as_ref();
            if matches!(
                id,
                "open" | "find" | "prefs" | "list" | "grid" | "keys" | "system"
            ) {
                let _ = app.emit("player-action", id);
            }
        })
        .setup(|app| {
            eprintln!("Lume +{:?} setup", desk::START.get().unwrap().elapsed());
            let access = desk::Access(app.path().app_config_dir()?);
            for arg in OPEN.lock().unwrap().iter() {
                let _ = access.allow(arg);
            }
            app.manage(access);
            app.manage(app.path().resource_dir()?);
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            engine,
            select,
            cancel,
            details,
            incoming,
            versions,
            language,desk::appearance,
            desk::import_doc,desk::reset_access,
            desk::default_projects,
            desk::ready,
            desk::updates
        ])
        .build(tauri::generate_context!())
        .expect("Lume Player")
        .run(|_app, _event| {
            #[cfg(target_os = "macos")]
            if let tauri::RunEvent::Opened { urls } = _event {
                for url in urls {
                    if let Ok(path) = url.to_file_path() {
                        let arg = path.to_string_lossy().into_owned();
                        if _app.state::<desk::Access>().allow(&arg).is_ok() {
                            OPEN.lock().unwrap().push(arg);
                        }
                    }
                }
            }
        });
}

#[cfg(test)]
mod tests {
    use super::*;
    use tauri::{
        ipc::{CallbackFn, InvokeBody},
        test,
        webview::InvokeRequest,
    };

    #[test]
    fn deadline() {
        let mut c = Command::new("sleep");
        c.arg("3");
        assert!(collect(c, EPOCH.load(Ordering::SeqCst), Duration::ZERO)
            .unwrap_err()
            .contains("massimo"));
        let mut c = Command::new("sleep");
        c.arg("3");
        assert!(collect(c, usize::MAX, Duration::from_secs(2))
            .unwrap_err()
            .contains("annullata"));
    }
    // No WebKit display required. The bundled Python process is real.
    #[test]
    fn ipc_to_core() {
        let root = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
        assert!(
            root.join("engine/runner").is_file(),
            "Run runtime/prepare.sh before Cargo"
        );
        let tmp = std::env::temp_dir().join(format!(
            "lume-test-{}-{}",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        fs::create_dir(&tmp).unwrap();
        let app = test::mock_builder()
            .manage(desk::Access(tmp.clone()))
            .manage(root)
            .invoke_handler(tauri::generate_handler![
                engine, select, cancel, details, incoming, versions
            ])
            .build(test::mock_context(test::noop_assets()))
            .unwrap();
        let view = tauri::WebviewWindowBuilder::new(&app, "main", Default::default())
            .build()
            .unwrap();
        let invoke = |op: &str, path: &str, backend: &str| {
            test::get_ipc_response(
                &view,
                InvokeRequest {
                    cmd: "engine".into(),
                    callback: CallbackFn(0),
                    error: CallbackFn(1),
                    url: "tauri://localhost".parse().unwrap(),
                    body: InvokeBody::Json(
                        serde_json::json!({"op":op,"path":path,"backend":backend}),
                    ),
                    headers: Default::default(),
                    invoke_key: test::INVOKE_KEY.into(),
                },
            )
            .map(|b| b.deserialize::<String>().unwrap())
        };
        assert!(invoke("other", "@", "cpu").is_err());
        assert!(invoke("inspect", "Cargo.toml", "auto").is_err());
        assert!(invoke("play", "@", "invalid").is_err());
        assert!(invoke("check", "@", "auto")
            .unwrap()
            .contains("Core 0.5.0rc1"));
        let file = PathBuf::from("../runtime/Orbit.lume")
            .canonicalize()
            .unwrap();
        assert!(invoke("inspect", file.to_str().unwrap(), "auto").is_err());
        app.state::<desk::Access>()
            .allow(file.to_str().unwrap())
            .unwrap();
        assert!(invoke("inspect", file.to_str().unwrap(), "auto")
            .unwrap()
            .contains("Orbita"));
        fs::remove_file(tmp.join("chosen.json")).unwrap();
        fs::remove_dir(tmp).unwrap();
        assert!(invoke("bench", "@", "cpu").unwrap().contains("mediana"));
    }
}
