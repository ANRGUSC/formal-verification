#![no_std]

#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}

// ---- original text ----
#[inline]
fn unextend_sign(val: i64, nbytes: usize) -> u64 {
    let shift = (8 - nbytes) * 8;
    (val << shift) as u64 >> shift
}

// ---- shim ----

#[no_mangle]
pub extern "C" fn cc2lean_D44(val: i64, nbytes: u32) -> u64 {
    unextend_sign(val, nbytes as usize)
}
