module.exports = {
    name: "AutoMod Triggered",
    category: "Moderation",
    nameSchemes: ["Store Rule As", "Store Channel As", "Store User As", "Store Content As", "Store Matched Content As"],
    
    initialize(client, data, run) {
      client.on('autoModerationActionExecution', async (guild, channel, user, options) => {
        if (!user.createDM) {
          user = await client.rest.users.get(user.id);
        }
        if (!guild.edit) {
          guild = await client.rest.guilds.get(guild.id);
        }
        if (options.rule) {
          rule = await guild.getAutoModerationRule(options.ruleID);
        }
        if (!channel.createMessage) {
          channel = await client.rest.channels.get(channel.id);
        }
        run([
          rule,
          channel,
          user,
          options.content,
          options.matchedContent
        ], { guild })
      })
    }
  };
  