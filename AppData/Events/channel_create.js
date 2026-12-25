module.exports = {
  name: "Channel Create",
  nameSchemes: ["Store Channel As"],
  category: "Channels",
  
  initialize(client, data, run) {
    client.on('channelCreate', (channel) => {
      run([
        channel
      ], channel)
    })
  }
};
