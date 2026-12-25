module.exports = {
  name: "Reaction Add",
  category: "Reactions",
  nameSchemes: ["Store Reaction As"],
  initialize(client, data, run) {
    client.on('messageReactionAdd', async (reactionMessage, author, emoji) => {
      if (!reactionMessage.delete) {
        reactionMessage = await client.rest.channels.getMessage(reactionMessage.channelID, reactionMessage.id);
      }
      run([
        {
          emoji: emoji.emoji.name,
          emojiID: emoji.emoji.id,
          author,
          message: reactionMessage
        }
      ], { guild: reactionMessage.guild })
    })
  }
};