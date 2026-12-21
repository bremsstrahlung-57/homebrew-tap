cask "bob-fm" do
  arch arm: "arm64", intel: "x86_64"

  version "0.2.0-beta.1"
  sha256 arm:   "0683f142ebfecfb424f525fb9d09091cc0e9c6d80ff7c684f7fd835ec42c6f4a",
         intel: "00a69af5fdb549b81416cdb05c79b508c35e04be452f6cfce69daa6e20045f50"

  url "https://github.com/bremsstrahlung-57/bob/releases/download/v#{version}/bob-v#{version}-macos-#{arch}.zip"
  name "Bob"
  desc "Desktop file manager with natural sorting and background file transfers"
  homepage "https://github.com/bremsstrahlung-57/bob"

  app "Bob.app"
end
