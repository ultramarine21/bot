module.exports = {
  name: "Channel Delete",
  nameSchemes: ["Store Channel As"],
  category: "Channels",
  
  initialize(client, data, run) {
    client.on('channelDelete', (channel) => {
      run([
        channel
      ], channel)
    })
  }
};
