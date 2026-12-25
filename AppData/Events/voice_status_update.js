module.exports = {
  name: "Voice Channel Status Update",
  category: "Voice Channels",
  nameSchemes: ["Store Channel As", "Store Status As"],
  async initialize(client, data, run) {
    client.on('voiceChannelStatusUpdate', async (channel, status) => {
      let chnl = await client.rest.channels.get(channel.id);
        run([
          chnl,
          status
        ], chnl)
    })
  }
};