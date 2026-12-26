cask "bob-fm" do
  arch arm: "arm64", intel: "x86_64"

  version "0.4.3"
  sha256 arm:   "91aa77dab81c2828a715259540f39ecaafaec3af9f3b8d36e5c886ebb3ddbb70",
         intel: "4132d894e125b8bbccd683db19aa6ee9212b09a856d5220fef21f0fd9087db4a"

  url "https://github.com/bremsstrahlung-57/bob/releases/download/v#{version}/bob-v#{version}-macos-#{arch}.zip"
  name "Bob"
  desc "Desktop file manager with natural sorting and background file transfers"
  homepage "https://github.com/bremsstrahlung-57/bob"

  app "Bob.app"
end
