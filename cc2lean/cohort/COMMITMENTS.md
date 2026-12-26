# Hashes that fix the shared cohort

| What | SHA-256 |
|---|---|
| Development side, version 1: `SHA256SUMS` over the manifest, contracts, kit and samples | `fa6d194d46856d8da51bd5f71e30954042d11daa1ef6371527a2f725262d53ea` |
| Held-out selection: `heldout.json` | `fe23d926239fbbd509b17c9514d795117d95ecfb092154bc79c8d529441d710b` |
| Held-out side, version 1: a random salt followed by `SHA256SUMS` over its manifest, contracts and samples | `126e28afb4ea93d0c32b5eed54188913a1ac5e4b074a7c729caacd41d573145f` |
| Development programs, version 1: `SHA256SUMS` over builds, contracts, samples and instruction lists | `b42de2140c3253f0c00a4efb961299fbd5438406da0eb9b2c59e7d39770a4471` |
| Held-out programs, version 1: a random salt followed by `SHA256SUMS` | `d39a2eae44aa8b8b82a0ee7b0178228b9a693bddd7685b51cebe4b087a5283bd` |
| Seed of the program choice, as hexadecimal text | `0f9f5113520ad64a8979c5ff5fc1daa21669d51d1b34e1dd2ce3c9382db5d02d` |

The held-out functions and programs, their projects and contracts are published after all four tools are frozen by commit. Until then only these hashes are public. The salt is published with them, so that nobody can test guesses against the hash before that.
