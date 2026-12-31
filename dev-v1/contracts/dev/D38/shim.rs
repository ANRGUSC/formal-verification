#![no_std]
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}

/// Compute the encoded length for an `n`-byte input and whether the output is `padded`.
#[inline]
const fn encoded_len_inner(n: usize, padded: bool) -> Option<usize> {
    match n.div_ceil(3).checked_mul(4) {
        Some(len) if padded => Some(len),
        Some(len) => {
            let rem = n % 3;
            len.checked_sub(if rem == 0 {
                0
            } else {
                3usize.checked_sub(rem).expect("should be in range")
            })
        }
        None => None,
    }
}

#[no_mangle]
pub extern "C" fn cc2lean_D38(n: u32, padded: u8) -> u64 {
    match encoded_len_inner(n as usize, padded != 0) {
        Some(len) if len <= u32::MAX as usize => len as u64,
        _ => u64::MAX,
    }
}
