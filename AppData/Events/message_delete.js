module.exports = {
  name: "Message Delete",
  category: "Messages",
  nameSchemes: ["Store Message As"],
  initialize(client, data, run) {
    client.on('messageDelete', async (message) => {
      run([
        message
      ], message)
    })
  }
};
