module.exports = {
  name: "Member Leave Server",
  category: "Members",
  nameSchemes: ["Store Member As"],
  async initialize(client, data, run) {
    client.on('guildMemberRemove', async (member) => {
      run([
        member
      ], member)
    })
  }
};
