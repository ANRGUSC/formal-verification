#![no_std]

#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}

// ---- original text ----
/// Check if a year is a leap year
pub(crate) const fn is_leap_year(year: i32) -> bool {
    year % 400 == 0 || (year % 4 == 0 && year % 100 != 0)
}

// ---- shim ----

#[no_mangle]
pub extern "C" fn cc2lean_D50(year: i32) -> u8 {
    is_leap_year(year) as u8
}
