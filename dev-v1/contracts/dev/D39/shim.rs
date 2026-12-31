#![no_std]
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}

/// Only for the native check, whose link of `core` asks for it.
#[cfg(debug_assertions)]
#[no_mangle]
extern "C" fn rust_eh_personality() {}

pub enum BigEndian {}

impl BigEndian {
    #[inline]
    fn write_u16(buf: &mut [u8], n: u16) {
        buf[..2].copy_from_slice(&n.to_be_bytes());
    }
}

#[no_mangle]
pub unsafe extern "C" fn cc2lean_D39(len: u32, buf: *mut u8, n: u16) {
    BigEndian::write_u16(core::slice::from_raw_parts_mut(buf, len as usize), n)
}
