cask "bob-fm" do
  arch arm: "arm64", intel: "x86_64"

  version "0.3.1"
  sha256 arm:   "1dfe092cd3a1c7b93f17bc68a6c49d8199402d728bf95a0ba38bbe005b8ab161",
         intel: "879bf1bbd819519fee2506097f27f0ba986f1a46e4ef400329ce6af6ad477381"

  url "https://github.com/bremsstrahlung-57/bob/releases/download/v#{version}/bob-v#{version}-macos-#{arch}.zip"
  name "Bob"
  desc "Desktop file manager with natural sorting and background file transfers"
  homepage "https://github.com/bremsstrahlung-57/bob"

  app "Bob.app"
end
