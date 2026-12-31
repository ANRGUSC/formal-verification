#![no_std]
use core::slice::{from_raw_parts, from_raw_parts_mut};

#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}

// Native check only: the prebuilt core library refers to this symbol, and nothing calls it with panic=abort.
#[cfg(target_arch = "x86_64")]
#[no_mangle]
extern "C" fn rust_eh_personality() {}

// ---- original text ----
/// Copies a &[u8] $src into a &mut [$ty] $dst for the endianness given by
/// $from_bytes (must be either from_be_bytes or from_le_bytes).
///
/// Panics if $src.len() != $dst.len() * size_of::<$ty>().
macro_rules! read_slice {
    ($src:expr, $dst:expr, $ty:ty, $from_bytes:ident) => {{
        const SIZE: usize = core::mem::size_of::<$ty>();
        // Check types:
        let src: &[u8] = $src;
        let dst: &mut [$ty] = $dst;
        assert_eq!(src.len(), dst.len() * SIZE);
        for (src, dst) in src.chunks_exact(SIZE).zip(dst.iter_mut()) {
            *dst = <$ty>::$from_bytes(src.try_into().unwrap());
        }
    }};
}

#[derive(Clone, Copy, Debug, Eq, Hash, Ord, PartialEq, PartialOrd)]
pub enum BigEndian {}

impl BigEndian {
    #[inline]
    fn read_u16_into(src: &[u8], dst: &mut [u16]) {
        read_slice!(src, dst, u16, from_be_bytes);
    }
}

// ---- shim ----

#[no_mangle]
pub unsafe extern "C" fn cc2lean_D42(count: u32, src: *const u8, dst: *mut u8) {
    let count = count as usize;
    let out = from_raw_parts_mut(dst, 2 * count);
    let mut a = [0u16; 32];
    for i in 0..count {
        a[i] = u16::from_le_bytes([out[2 * i], out[2 * i + 1]]);
    }
    BigEndian::read_u16_into(from_raw_parts(src, 2 * count), &mut a[..count]);
    for i in 0..count {
        let b = a[i].to_le_bytes();
        out[2 * i] = b[0];
        out[2 * i + 1] = b[1];
    }
}
