{ pkgs ? import <nixpkgs> {} }:
let
  dictionaries = pkgs.runCommand "tux-english-russian-ocr" {} ''
    mkdir -p "$out"
    ln -s ${pkgs.tesseract.languages.eng} "$out/eng.traineddata"
    ln -s ${pkgs.tesseract.languages.rus} "$out/rus.traineddata"
  '';
in pkgs.mkShell {
  packages = [ pkgs.python3 pkgs.grim pkgs.tesseract pkgs.quickshell pkgs.playerctl ];
  TUX_TESSDATA_DIR = dictionaries;
}
