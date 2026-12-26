cask "bob-fm" do
  arch arm: "arm64", intel: "x86_64"

  version "0.4.2"
  sha256 arm:   "4c17a4b1b355967fa07e7106aa3acd99ed1c48f069d2262d08370e3b344dd048",
         intel: "71e9840138bbc894d1f2dfd4649916751949e7a8342fc02f9a12142e33fc8a37"

  url "https://github.com/bremsstrahlung-57/bob/releases/download/v#{version}/bob-v#{version}-macos-#{arch}.zip"
  name "Bob"
  desc "Desktop file manager with natural sorting and background file transfers"
  homepage "https://github.com/bremsstrahlung-57/bob"

  app "Bob.app"
end
