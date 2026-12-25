module.exports = {
  name: "Poll Vote Add",
  category: "Polls",
  nameSchemes: ["Store Poll As"],
  initialize(client, data, run) {
    client.on('messagePollVoteAdd', (message, author, emoji) => {
      run([
        {
          emoji: emoji.name,
          emojiID: emoji.id,
          author,
          message: message
        }
      ], {guild: message.guild})
    })
  }
};