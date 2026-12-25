module.exports = {
  name: "Channel Pins Update",
  nameSchemes: ["Store Channel As"],
  category: "Channels",
  
  initialize(client, data, run) {
    client.on('channelPinsUpdate', (channel) => {
      run([
        channel
      ], channel)
    })
  }
};
