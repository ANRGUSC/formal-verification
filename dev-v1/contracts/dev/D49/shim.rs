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
pub enum LittleEndian {}

impl LittleEndian {
    #[inline]
    fn read_uint(buf: &[u8], nbytes: usize) -> u64 {
        let mut out = [0; 8];
        assert!(1 <= nbytes && nbytes <= out.len() && nbytes <= buf.len());
        out[..nbytes].copy_from_slice(&buf[..nbytes]);
        u64::from_le_bytes(out)
    }
}

// ---- shim ----

#[no_mangle]
pub unsafe extern "C" fn cc2lean_D49(len: u32, buf: *const u8, nbytes: u32) -> u64 {
    LittleEndian::read_uint(from_raw_parts(buf, len as usize), nbytes as usize)
}
