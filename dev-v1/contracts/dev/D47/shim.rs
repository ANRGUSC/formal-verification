#![no_std]
use core::cell::Cell;
use core::ops::{Bound, RangeBounds};

#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}

// Native check only: the prebuilt core library refers to this symbol, and nothing calls it with panic=abort.
#[cfg(target_arch = "x86_64")]
#[no_mangle]
extern "C" fn rust_eh_personality() {}

// ---- model of std::thread_local for the one running thread ----
struct LocalKey(Cell<Rng>);
unsafe impl Sync for LocalKey {}
impl LocalKey {
    fn with<R>(&'static self, f: impl FnOnce(&Cell<Rng>) -> R) -> R {
        f(&self.0)
    }
}
static RNG: LocalKey = LocalKey(Cell::new(Rng { x: 0, y: 0, c: 0 }));

// ---- original text ----
/// A random number generator.
#[derive(Debug, PartialEq, Eq)]
pub struct Rng {
    x: u64,
    y: u64,
    c: u64,
}

impl Clone for Rng {
    /// Clones the generator, copying its current state.
    fn clone(&self) -> Rng {
        Rng {
            x: self.x,
            y: self.y,
            c: self.c,
        }
    }
}

macro_rules! rng_integer {
    ($t:tt, $unsigned_t:tt, $gen:tt, $mod:tt, $doc:tt) => {
        #[doc = $doc]
        ///
        /// Panics if the range is empty.
        #[inline]
        pub fn $t(&mut self, range: impl RangeBounds<$t>) -> $t {
            let panic_empty_range = || {
                panic!(
                    "empty range: {:?}..{:?}",
                    range.start_bound(),
                    range.end_bound()
                )
            };

            let low = match range.start_bound() {
                Bound::Unbounded => $t::MIN,
                Bound::Included(&x) => x,
                Bound::Excluded(&x) => x.checked_add(1).unwrap_or_else(panic_empty_range),
            };

            let high = match range.end_bound() {
                Bound::Unbounded => $t::MAX,
                Bound::Included(&x) => x,
                Bound::Excluded(&x) => x.checked_sub(1).unwrap_or_else(panic_empty_range),
            };

            if low > high {
                panic_empty_range();
            }

            if low == $t::MIN && high == $t::MAX {
                self.$gen() as $t
            } else {
                let len = high.wrapping_sub(low).wrapping_add(1);
                low.wrapping_add(self.$mod(len as $unsigned_t as _) as $t)
            }
        }
    };
}

/// The multiplier of MWC192X, from https://prng.di.unimi.it/MWC192X.c
const MWC_A2: u64 = 0xff4e24dd418f5433;

/// Computes `(a * b) >> 32`.
#[inline]
fn mul_high_u32(a: u32, b: u32) -> u32 {
    (((a as u64) * (b as u64)) >> 32) as u32
}

impl Rng {
    /// Generates a random `u32`.
    #[inline]
    fn gen_u32(&mut self) -> u32 {
        self.gen_u64() as u32
    }

    /// Generates a random `u64`.
    #[inline]
    fn gen_u64(&mut self) -> u64 {
        // The scrambler X: the most recent digit xored with the carry
        let result = self.y ^ self.c;

        let t = (MWC_A2 as u128)
            .wrapping_mul(self.x as u128)
            .wrapping_add(self.c as u128);
        self.x = self.y;
        self.y = t as u64;
        self.c = (t >> 64) as u64;
        result
    }

    /// Generates a random `u32` in `0..n`.
    #[inline]
    fn gen_mod_u32(&mut self, n: u32) -> u32 {
        // Adapted from: https://lemire.me/blog/2016/06/30/fast-random-shuffling/
        let mut r = self.gen_u32();
        let mut hi = mul_high_u32(r, n);
        let mut lo = r.wrapping_mul(n);
        if lo < n {
            let t = n.wrapping_neg() % n;
            while lo < t {
                r = self.gen_u32();
                hi = mul_high_u32(r, n);
                lo = r.wrapping_mul(n);
            }
        }
        hi
    }

    /// Generates a random `bool`.
    #[inline]
    pub fn bool(&mut self) -> bool {
        self.u8(..) % 2 == 0
    }

    rng_integer!(
        u8,
        u8,
        gen_u32,
        gen_mod_u32,
        "Generates a random `u8` in the given range."
    );
}

/// Run an operation with the current thread-local generator.
#[inline]
fn with_rng<R>(f: impl FnOnce(&mut Rng) -> R) -> R {
    RNG.with(|rng| {
        let current = rng.replace(Rng { c: 1, x: 0, y: 0 });

        let mut restore = RestoreOnDrop { rng, current };

        f(&mut restore.current)
    })
}

/// Make sure the original RNG is restored even on panic.
struct RestoreOnDrop<'a> {
    rng: &'a Cell<Rng>,
    current: Rng,
}

impl Drop for RestoreOnDrop<'_> {
    fn drop(&mut self) {
        self.rng.set(self.current.clone());
    }
}

/// Generates a random `bool`.
#[inline]
pub fn bool() -> bool {
    with_rng(|r| r.bool())
}

// ---- shim ----

unsafe fn word(p: *const u8) -> u64 {
    u64::from_le_bytes(*(p as *const [u8; 8]))
}

unsafe fn load(state: *const u8) {
    RNG.0.set(Rng { x: word(state), y: word(state.add(8)), c: word(state.add(16)) });
}

unsafe fn store(state: *mut u8) {
    let r = RNG.0.replace(Rng { x: 0, y: 0, c: 0 });
    *(state as *mut [u8; 8]) = r.x.to_le_bytes();
    *(state.add(8) as *mut [u8; 8]) = r.y.to_le_bytes();
    *(state.add(16) as *mut [u8; 8]) = r.c.to_le_bytes();
}

#[no_mangle]
pub unsafe extern "C" fn cc2lean_D47(state: *mut u8) -> u8 {
    load(state);
    let r = bool();
    store(state);
    r as u8
}
