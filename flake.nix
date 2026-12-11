{
  description = "UNIR - Processamento de Imagens - Projeto Final";
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  outputs = { self, nixpkgs }:
    let
      pkgs = nixpkgs.legacyPackages.x86_64-linux;
    in
    {
      devShells.x86_64-linux.default = pkgs.mkShell {
        packages = [
          (pkgs.octave.withPackages (ps: [ ps.image ]))
          (pkgs.python3.withPackages (ps: [ ps.numpy ps.pandas ps.scikit-learn ps.matplotlib ps.pillow ]))
          (pkgs.texliveMedium.withPackages (ps: [ ps.latexmk ps.titlesec ps.caption ps.preprint ]))
        ];
      };
    };
}
