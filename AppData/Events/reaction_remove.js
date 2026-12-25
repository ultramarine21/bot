module.exports = {
  name: "Reaction Remove",
  category: "Reactions",
  nameSchemes: ["Store Reaction As"],
  initialize(client, data, run) {
    client.on('messageReactionRemove', async (reactionMessage, author, emoji) => {
      if (!reactionMessage.delete) {
        reactionMessage = await client.rest.channels.getMessage(reactionMessage.channelID, reactionMessage.id);
      }
      if (emoji.emoji) {
        emoji = emoji.emoji;
      }
      run([
        {
          emoji: emoji.name,
          emojiID: emoji.id,
          author,
          message: reactionMessage
        }
      ], { guild: reactionMessage.guild })
    })
  }
}
