#![no_std]
use core::ptr::copy_nonoverlapping;
use core::slice::{from_raw_parts_mut};

#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}

// Native check only: the prebuilt core library refers to this symbol, and nothing calls it with panic=abort.
#[cfg(target_arch = "x86_64")]
#[no_mangle]
extern "C" fn rust_eh_personality() {}

// ---- original text ----
#[inline]
fn pack_size(n: u64) -> usize {
    (8 - ((n | 1).leading_zeros() >> 3)) as usize
}

#[derive(Clone, Copy, Debug, Eq, Hash, Ord, PartialEq, PartialOrd)]
pub enum LittleEndian {}

impl LittleEndian {
    #[inline]
    fn write_uint(buf: &mut [u8], n: u64, nbytes: usize) {
        assert!(pack_size(n) <= nbytes && nbytes <= 8);
        assert!(nbytes <= buf.len());
        unsafe {
            let bytes = *(&n.to_le() as *const u64 as *const [u8; 8]);
            copy_nonoverlapping(bytes.as_ptr(), buf.as_mut_ptr(), nbytes);
        }
    }
}

// ---- shim ----

#[no_mangle]
pub unsafe extern "C" fn cc2lean_D48(len: u32, buf: *mut u8, n: u64, nbytes: u32) {
    LittleEndian::write_uint(from_raw_parts_mut(buf, len as usize), n, nbytes as usize);
}
