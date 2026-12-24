fn main() {
    if std::env::var("CARGO_CFG_TARGET_OS").unwrap() == "macos" {
        println!("cargo:rerun-if-changed=src/apple.m");
        println!("cargo:rustc-link-lib=framework=AppKit");
        cc::Build::new()
            .file("src/apple.m")
            .flag("-fobjc-arc")
            .flag("-fblocks")
            .compile("prisma");
    }
    tauri_build::build()
}
