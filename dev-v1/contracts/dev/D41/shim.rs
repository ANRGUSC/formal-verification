#![no_std]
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
#[derive(Clone, Copy, Debug, Eq, Hash, Ord, PartialEq, PartialOrd)]
pub enum LittleEndian {}

impl LittleEndian {
    #[inline]
    fn from_slice_u16(numbers: &mut [u16]) {
        if cfg!(target_endian = "big") {
            for n in numbers {
                *n = n.to_le();
            }
        }
    }
}

// ---- shim ----

#[no_mangle]
pub unsafe extern "C" fn cc2lean_D41(count: u32, numbers: *mut u8) {
    let count = count as usize;
    let mem = from_raw_parts_mut(numbers, 2 * count);
    let mut a = [0u16; 32];
    for i in 0..count {
        a[i] = u16::from_le_bytes([mem[2 * i], mem[2 * i + 1]]);
    }
    LittleEndian::from_slice_u16(&mut a[..count]);
    for i in 0..count {
        let b = a[i].to_ne_bytes();
        mem[2 * i] = b[0];
        mem[2 * i + 1] = b[1];
    }
}
