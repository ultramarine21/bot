module.exports = {
  name: "Bot Leave Server",
  category: "Servers",
  nameSchemes: ["Store Server As"],
  initialize(client, data, run) {
    client.on('guildDelete', (guild) => {
      run([
        guild
      ], {guild})
    })
  }
};
