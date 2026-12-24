use super::*;
use tauri_plugin_updater::UpdaterExt;
fn err(e: impl std::fmt::Display) -> String {
    e.to_string()
}
pub fn grant<R: tauri::Runtime>(app: &tauri::AppHandle<R>, path: &str) -> Result<(), String> {
    let base = app.path().app_config_dir().map_err(err)?;
    fs::create_dir_all(&base).map_err(err)?;
    let dir = fs::canonicalize(path).map_err(err)?;
    if dir.parent().is_none() || !dir.is_dir() || dir != PathBuf::from(path) {
        return Err("Seleziona una directory reale".into());
    }
    fs::write(base.join("projects-root"), path).map_err(err)
}
#[tauri::command]
pub async fn import_doc(app:tauri::AppHandle,folder:String)->Result<String,String>{
    let action="import";
    let source:String;
    let mut target=String::new();
    let dir = app
        .path()
        .app_config_dir()
        .map_err(err)?
        .join("projects-root");
    if fs::read_to_string(dir).ok() != Some(folder.clone()) {
        return Err("Conferma la cartella in Impostazioni → Generali.".into());
    }
    {
        let Some(item) = rfd::AsyncFileDialog::new()
            .add_filter("Lume", &["lume"])
            .pick_file()
            .await
        else {
            return Ok("null".into());
        };
        source = item.path().to_str().ok_or("Nome non valido")?.into();
        let (path, _) = file(&source)?;
        if !target.is_empty() {
            target.push('/')
        }
        target.push_str(path.file_name().unwrap().to_str().unwrap());
    }
    let runner = app
        .path()
        .resource_dir()
        .map_err(err)?
        .join("engine/runner");
    tauri::async_runtime::spawn_blocking(move || {
        let out = Command::new(runner)
            .args([
                "projects",
                &folder,
                &serde_json::json!([action, source, target]).to_string(),
            ])
            .output()
            .map_err(err)?;
        if !out.status.success() {
            return Err(String::from_utf8_lossy(&out.stderr)
                .lines()
                .last()
                .unwrap_or("Errore cartella")
                .to_string());
        }
        Ok(serde_json::json!(target).to_string())
    })
    .await
    .map_err(err)?
}
static SHOWN: AtomicUsize = AtomicUsize::new(0);
#[tauri::command]
pub fn ready(window: tauri::WebviewWindow) -> Result<(), String> {
    if SHOWN.swap(1, Ordering::SeqCst) == 0 {
        eprintln!("Lume +{:?} frontend ready", START.get().unwrap().elapsed());
        window.show().map_err(err)?;
        window.set_focus().map_err(err)?;
    }
    Ok(())
}
pub static START: std::sync::OnceLock<Instant> = std::sync::OnceLock::new();
fn rgb(s: &str) -> Result<u32, String> {
    if s.len() != 7 || !s.starts_with('#') || !s[1..].bytes().all(|b| b.is_ascii_hexdigit()) {
        return Err("Colore non valido".into());
    }
    u32::from_str_radix(&s[1..], 16).map_err(err)
}
#[tauri::command]
pub fn appearance(window: tauri::WebviewWindow, color: String, mode: i32) -> Result<(), String> {
    let value = rgb(&color)?;
    #[cfg(target_os = "macos")]
    window
        .clone()
        .run_on_main_thread(move || {
            extern "C" {
                fn prisma(raw: *mut std::ffi::c_void, rgb: u32, mode: i32);
            }
            if let Ok(ptr) = window.ns_window() {
                unsafe { prisma(ptr, value, mode) }
            }
        })
        .map_err(err)?;
    #[cfg(not(target_os = "macos"))]
    let _ = (value, mode, window);
    Ok(())
}
const CHANNEL: Option<&str> = option_env!("LUME_UPDATE_URL");
const KEY: Option<&str> = option_env!("LUME_UPDATE_PUBKEY");
fn secure(url: &tauri::Url) -> bool {
    url.scheme() == "https"
        && url.host().is_some()
        && url.username().is_empty()
        && url.password().is_none()
}
fn validate(version: &str, url: &tauri::Url, sig: &str) -> Result<(), String> {
    if !secure(url)
        || sig.trim().is_empty()
        || semver::Version::parse(version)
            .map_err(err)?
            .cmp_precedence(&semver::Version::parse(env!("CARGO_PKG_VERSION")).unwrap())
            != std::cmp::Ordering::Greater
    {
        return Err("Release non valida".into());
    }
    Ok(())
}
#[tauri::command]
pub async fn updates(
    app: tauri::AppHandle,
    install: String,
    status: bool,
) -> Result<String, String> {
    let (Some(url), Some(key)) = (CHANNEL, KEY) else {
        return Ok("off".into());
    };
    let endpoint = tauri::Url::parse(url).map_err(err)?;
    if !secure(&endpoint) || key.trim().is_empty() {
        return Err("Configurazione non valida".into());
    }
    if status {
        return Ok("on".into());
    }
    let checker = app
        .updater_builder()
        .endpoints(vec![endpoint])
        .map_err(err)?
        .pubkey(key)
        .timeout(Duration::from_secs(15))
        .build()
        .map_err(err)?;
    let Some(update) = checker
        .check()
        .await
        .map_err(|_| "Verifica non riuscita. Controlla rete e manifest.")?
    else {
        return Ok(String::new());
    };
    validate(&update.version, &update.download_url, &update.signature)?;
    if !install.is_empty() {
        if update.version != install {
            return Err("Release cambiata. Ripeti la verifica.".into());
        }
        update
            .download_and_install(|_, _| {}, || {})
            .await
            .map_err(|_| "Installazione interrotta. Controlla rete, firma e permessi.")?;
        return Ok("restart".into());
    }
    Ok(update.version)
}
#[test]
fn manifest_and_icon() {
    use tauri_plugin_updater::RemoteRelease;
    let fixture = r#"{"version":"1.0.0","platforms":{"darwin-aarch64":{"url":"https://example.invalid/test","signature":"invalid"}}}"#;
    assert!(serde_json::from_str::<RemoteRelease>(fixture).is_ok());
    assert!(serde_json::from_str::<RemoteRelease>("{}").is_err());
    let url = tauri::Url::parse("https://example.invalid/test").unwrap();
    for v in ["0.1.0", env!("CARGO_PKG_VERSION"), "bad"] {
        assert!(validate(v, &url, "x").is_err())
    }
    assert!(validate("1.0.0", &url, "").is_err());
    assert!(validate(
        "1.0.0",
        &tauri::Url::parse("http://example.invalid").unwrap(),
        "x"
    )
    .is_err());
    assert_eq!(rgb("#fc12A0").unwrap(), 0xfc12a0);
    assert!(rgb("#zz0012").is_err());
    let conf: serde_json::Value = serde_json::from_str(include_str!("../tauri.conf.json")).unwrap();
    assert_eq!(conf["app"]["windows"][0]["visible"], false);
}
#[test]
fn offline_update() {
    let mut ctx = tauri::test::mock_context(tauri::test::noop_assets());
    ctx.config_mut().plugins.0.insert(
        "updater".into(),
        serde_json::json!({"pubkey":"","requireSignedVersion":true}),
    );
    let app = tauri::test::mock_builder()
        .plugin(tauri_plugin_updater::Builder::new().build())
        .build(ctx)
        .unwrap();
    let builder = app
        .updater_builder()
        .endpoints(vec![
            tauri::Url::parse("https://example.invalid/test").unwrap()
        ])
        .unwrap()
        .pubkey("invalid")
        .target("darwin-aarch64")
        .build()
        .unwrap();
    let mut fixture = serde_json::json!({"version":"99.0.0","platforms":{"darwin-aarch64":{"url":"https://example.invalid/test","signature":"invalid"}}});
    assert!(builder
        .restore_update(fixture.clone())
        .unwrap()
        .unwrap()
        .verify(b"untrusted")
        .is_err());
    fixture["version"] = "0.0.1".into();
    assert!(builder.restore_update(fixture).unwrap().is_none());
}

// The frontend cannot grant itself read access by editing localStorage.
pub struct Access(pub PathBuf);
impl Access {
    fn external(&self) -> Vec<String> {
        fs::read(self.0.join("chosen.json"))
            .ok()
            .and_then(|v| serde_json::from_slice(&v).ok())
            .unwrap_or_default()
    }
    pub fn allow(&self, path: &str) -> Result<(), String> {
        file(path)?;
        let mut list = self.external();
        list.retain(|x| x != path);
        list.insert(0, path.to_owned());
        list.truncate(150);
        fs::create_dir_all(&self.0).map_err(err)?;
        fs::write(
            self.0.join("chosen.json"),
            serde_json::to_vec(&list).map_err(err)?,
        )
        .map_err(err)
    }
    pub fn check(&self, path: &str) -> Result<(), String> {
        let root = fs::read_to_string(self.0.join("projects-root")).unwrap_or_default();
        if (!root.is_empty() && PathBuf::from(path).starts_with(&root))
            || self.external().iter().any(|x| x == path)
        {
            file(path)?;
            return Ok(());
        }
        Err("Questo documento si trova fuori dalla raccolta. Selezionalo di nuovo con Apri per accedervi.".into())
    }
}

#[tauri::command]
pub fn default_projects(app: tauri::AppHandle, create: bool) -> Result<String,String> {
    let config = app.path().app_config_dir().map_err(err)?.join("projects-root");
    if let Ok(existing) = fs::read_to_string(config) {
        if !existing.is_empty() { return Ok(existing); }
    }
    for base in [app.path().document_dir(), app.path().home_dir()].into_iter().flatten() {
        if !base.is_dir() {continue}
        let Ok(base)=base.canonicalize() else {continue};
        let parent=base.join("Lume");
        let path=parent.join("Projects");
        if [&parent,&path].iter().any(|p| p.is_symlink() || (p.exists() && !p.is_dir())) {continue}
        if create {
            if fs::create_dir_all(&path).is_err() {continue}
            grant(&app,path.to_str().ok_or("Percorso non valido")?)?;
        }
        return Ok(path.to_string_lossy().into_owned())
    }
    Err("Scegli una cartella progetti accessibile.".into())
}

#[tauri::command]
pub fn reset_access(app:tauri::AppHandle)->Result<(),String>{
    let dir=app.path().app_config_dir().map_err(err)?;
    for name in ["projects-root","chosen.json"] {
        match fs::remove_file(dir.join(name)) {
            Ok(())=>{},
            Err(e) if e.kind()==std::io::ErrorKind::NotFound=>{},
            Err(e)=>return Err(err(e))
        }
    }
    OPEN.lock().unwrap().clear();
    Ok(())
}
