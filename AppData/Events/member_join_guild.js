module.exports = {
  name: "Member Join Server",
  category: "Members",
  nameSchemes: ["Store Member As"],
  async initialize(client, data, run) {
    client.on('guildMemberAdd', async (member) => {
      let user = member.user;
      user.member = member;
      run([
        user
      ], member)
    })
  }
};