use wasm_bindgen::prelude::*;

#[wasm_bindgen]
pub fn checksum(input: &str) -> u32 {
    input.bytes().fold(0u32, |acc, byte| acc.wrapping_mul(31).wrapping_add(byte as u32))
}
