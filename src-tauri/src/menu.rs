use tauri::{
    menu::{Menu, MenuItem, PredefinedMenuItem as P, Submenu},
    AppHandle, Runtime,
};
pub fn build<R: Runtime>(a: &AppHandle<R>) -> tauri::Result<Menu<R>> {
    localized(a,true)
}
pub fn localized<R: Runtime>(a:&AppHandle<R>,en:bool)->tauri::Result<Menu<R>> {
    let action = |id: &str, name: &str, key: &str| MenuItem::with_id(a, id, name, true, Some(key));
    let prefs = action("prefs", if en {"Settings…"}else{"Impostazioni…"}, "CmdOrCtrl+,")?;
    Menu::with_items(
        a,
        &[
            #[cfg(target_os = "macos")]
            &Submenu::with_items(
                a,
                "Lume Player",
                true,
                &[
                    &P::about(a, None, None)?,
                    &prefs,
                    &P::separator(a)?,
                    &P::services(a, None)?,
                    &P::hide(a, None)?,
                    &P::hide_others(a, None)?,
                    &P::quit(a, None)?,
                ],
            )?,
            &Submenu::with_items(
                a,
                "File",
                true,
                &[
                    &action("open", if en {"Open…"}else{"Apri…"}, "CmdOrCtrl+O")?,
                    #[cfg(not(target_os = "macos"))]
                    &prefs,
                    &P::separator(a)?,
                    &P::close_window(a, None)?,
                    #[cfg(not(target_os = "macos"))]
                    &P::quit(a, None)?,
                ],
            )?,
            &Submenu::with_items(
                a,
                if en {"Edit"}else{"Modifica"},
                true,
                &[
                    &P::undo(a, None)?,
                    &P::redo(a, None)?,
                    &P::separator(a)?,
                    &P::cut(a, None)?,
                    &P::copy(a, None)?,
                    &P::paste(a, None)?,
                    &P::select_all(a, None)?,
                    &action("find", if en {"Search library"}else{"Cerca nella raccolta"}, "CmdOrCtrl+F")?,
                ],
            )?,
            &Submenu::with_items(
                a,
                if en {"View"}else{"Vista"},
                true,
                &[
                    &action("grid", if en {"Grid"}else{"Griglia"}, "CmdOrCtrl+1")?,
                    &action("list", if en {"List"}else{"Lista"}, "CmdOrCtrl+2")?,
                    &P::minimize(a, None)?,
                    #[cfg(target_os = "macos")]
                    &P::fullscreen(a, None)?,
                ],
            )?,
            &Submenu::with_items(
                a,
                if en {"Help"}else{"Aiuto"},
                true,
                &[
                    &action("keys", if en {"Presenter controls"}else{"Comandi di presentazione"}, "F1")?,
                    &MenuItem::with_id(a, "system", if en {"System and diagnostics"}else{"Sistema e diagnostica"}, true, None::<&str>)?,
                ],
            )?,
        ],
    )
}
