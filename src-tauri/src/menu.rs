use tauri::{
    menu::{Menu, MenuItem, PredefinedMenuItem as P, Submenu},
    AppHandle, Runtime,
};
pub fn build<R: Runtime>(a: &AppHandle<R>) -> tauri::Result<Menu<R>> {
    let action = |id: &str, name: &str, key: &str| MenuItem::with_id(a, id, name, true, Some(key));
    let prefs = action("prefs", "Impostazioni…", "CmdOrCtrl+,")?;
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
                    &action("open", "Apri…", "CmdOrCtrl+O")?,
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
                "Modifica",
                true,
                &[
                    &P::undo(a, None)?,
                    &P::redo(a, None)?,
                    &P::separator(a)?,
                    &P::cut(a, None)?,
                    &P::copy(a, None)?,
                    &P::paste(a, None)?,
                    &P::select_all(a, None)?,
                    &action("find", "Cerca nella raccolta", "CmdOrCtrl+F")?,
                ],
            )?,
            &Submenu::with_items(
                a,
                "Vista",
                true,
                &[
                    &action("grid", "Griglia", "CmdOrCtrl+1")?,
                    &action("list", "Lista", "CmdOrCtrl+2")?,
                    &P::minimize(a, None)?,
                    #[cfg(target_os = "macos")]
                    &P::fullscreen(a, None)?,
                ],
            )?,
            &Submenu::with_items(
                a,
                "Aiuto",
                true,
                &[
                    &action("keys", "Comandi di presentazione", "F1")?,
                    &MenuItem::with_id(a, "system", "Sistema e diagnostica", true, None::<&str>)?,
                ],
            )?,
        ],
    )
}
