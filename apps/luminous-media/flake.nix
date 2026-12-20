{
  description = "Luminous Media local-first prototype development shell";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" ];
      forAllSystems = nixpkgs.lib.genAttrs systems;
    in {
      devShells = forAllSystems (system:
        let
          pkgs = import nixpkgs { inherit system; };
        in {
          default = pkgs.mkShell {
            packages = [
              pkgs.rustup
              pkgs.trunk
              pkgs.python3
            ];
            shellHook = ''
              echo "Luminous Media development shell"
              echo "Rust toolchain and wasm target are pinned by rust-toolchain.toml"
            '';
          };
        });
    };
}
