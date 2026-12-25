cask "bob-fm" do
  arch arm: "arm64", intel: "x86_64"

  version "0.4.1"
  sha256 arm:   "d3ff7a3b2471557d7b376fd2ab8604d446a95e1b6bdb96677d31087d4579b877",
         intel: "46af599ac860f04afd525ff1b4741ff6d287908cbc1da3adca4a713ea735ad8d"

  url "https://github.com/bremsstrahlung-57/bob/releases/download/v#{version}/bob-v#{version}-macos-#{arch}.zip"
  name "Bob"
  desc "Desktop file manager with natural sorting and background file transfers"
  homepage "https://github.com/bremsstrahlung-57/bob"

  app "Bob.app"
end
