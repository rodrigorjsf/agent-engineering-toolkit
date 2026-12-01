fn main() {
    cbindgen::generate(".")
        .expect("header generation failed")
        .write_to_file("include/shared_lib.h");
}
