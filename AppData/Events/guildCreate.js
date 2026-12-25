module.exports = {
  name: "Bot Join Server",
  category: "Servers",
  nameSchemes: ["Store Server As"],
  initialize(client, data, run) {
    client.on('guildCreate', (guild) => {
      run([
        guild
      ], {guild})
    })
  }
};
