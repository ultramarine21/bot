module.exports = {
  data: {
    name: "Set Audio Volume",
  },
  category: "Music",
  UI: [
    {
      element: "input",
      name: "Volume",
      storeAs: "volume"
    }
  ],
  subtitle: "$[volume]$",
  run(values, message, client, bridge) {
    let utilities = bridge.getGlobal({
      class: "voice",
      name: bridge.guild.id,
    });
    utilities.nowPlaying.audio.volume.setVolume(Number(bridge.transf(values.volume)));
  },
};