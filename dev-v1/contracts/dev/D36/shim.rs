#![no_std]
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}

/// Only for the native check, whose link of `core` asks for it.
#[cfg(debug_assertions)]
#[no_mangle]
extern "C" fn rust_eh_personality() {}

const fn div_mod_floor(val: i32, div: i32) -> (i32, i32) {
    (val.div_euclid(div), val.rem_euclid(div))
}

#[no_mangle]
pub extern "C" fn cc2lean_D36(val: i32, div: i32) -> u64 {
    let (q, r) = div_mod_floor(val, div);
    q as u32 as u64 | (r as u32 as u64) << 32
}
