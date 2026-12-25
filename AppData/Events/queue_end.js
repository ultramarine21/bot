module.exports = {
  name: "Queue End",
  category: "Music",
  nameSchemes: ["Store Voice Channel As"],
  initialize(client, data, run) {
    client.on('queueEnd', (guild, channel) => {
        run([
          channel
        ], {guild})
    })
  }
};