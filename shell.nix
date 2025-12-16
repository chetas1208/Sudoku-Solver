{ pkgs ? import <nixpkgs> {} }:

let
  backend  = import ./backend/shell.nix  { inherit pkgs; };
  frontend = import ./frontend/shell.nix { inherit pkgs; };
in
  pkgs.mkShell {
    inputsFrom = [ backend frontend ];

    LD_LIBRARY_PATH = pkgs.lib.makeLibraryPath (with pkgs; [
      stdenv.cc.cc
      "/run/opengl-driver"
    ]);
  }