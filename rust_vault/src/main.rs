use oqs::kem::*;
use std::fs;

fn main() {
    // Kyber1024 (availability depends on oqs crate support)
    let kem = Kem::new(Algorithm::Kyber1024).unwrap();
    let (pk, sk) = kem.keypair().unwrap();

    fs::create_dir_all("vault").unwrap();
    fs::write("vault/pubkey.der", pk.as_ref()).unwrap();
    fs::write("vault/seckey.der", sk.as_ref()).unwrap();

    println!("Kyber keys generated.");
}
