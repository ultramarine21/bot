module.exports = {
  name: "Role Delete",
  category: "Roles",
  nameSchemes: ["Store Role As"],
  initialize(client, data, run) {
    client.on('guildRoleDelete', (role) => {
      run([
        role
      ], role)
    })
  }
};
