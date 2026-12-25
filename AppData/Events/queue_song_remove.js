module.exports = {
  name: "Queue Song Remove",
  category: "Music",
  nameSchemes: ["Store Voice Channel As"],
  initialize(client, data, run) {
    client.on('queueSongRemove', (guild, channel) => {
        run([
          channel
        ], {guild})
    })
  }
};