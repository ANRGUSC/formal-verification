#![no_std]
use core::slice::{from_raw_parts};

#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}

// Native check only: the prebuilt core library refers to this symbol, and nothing calls it with panic=abort.
#[cfg(target_arch = "x86_64")]
#[no_mangle]
extern "C" fn rust_eh_personality() {}

// ---- original text ----
#[derive(Clone, Copy, Debug, Eq, Hash, Ord, PartialEq, PartialOrd)]
pub enum BigEndian {}

impl BigEndian {
    #[inline]
    fn read_u64(buf: &[u8]) -> u64 {
        u64::from_be_bytes(buf[..8].try_into().unwrap())
    }
}

// ---- shim ----

#[no_mangle]
pub unsafe extern "C" fn cc2lean_D43(len: u32, buf: *const u8) -> u64 {
    BigEndian::read_u64(from_raw_parts(buf, len as usize))
}
