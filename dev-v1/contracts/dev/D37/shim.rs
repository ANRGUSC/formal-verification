#![no_std]
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}

/// Computes `(a * b) >> 32`.
#[inline]
fn mul_high_u32(a: u32, b: u32) -> u32 {
    (((a as u64) * (b as u64)) >> 32) as u32
}

#[no_mangle]
pub extern "C" fn cc2lean_D37(a: u32, b: u32) -> u32 {
    mul_high_u32(a, b)
}
