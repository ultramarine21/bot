module.exports = {
  category: "Reactions",
  data: { name: "Remove Reaction", user: {type: "me", value: ''} },
  UI: [
    {
      element: "message",
      storeAs: "message",
    },
    "-",
    {
      element: "inputGroup",
      nameSchemes: ["Emoji Name", "Emoji ID"],
      storeAs: ["emojiName", "emojiID"],
      placeholder: ["Can Also Be An Emoji", "Optional"]
    },
    "-",
    {
      element: "user",
      name: "Remove Reaction of User",
      storeAs: "user",
      also: {
        me: "Bot"
      },
      and: {
        me: false
      }
    }
  ],


  compatibility: ["Any"],

  subtitle: (values, constants) => {
    let user = values.user.type == 'me' ? "Bot" : constants.user(values.user);
    return `From ${constants.message(values.message)} By ${user} - Emoji${values.emojiID ? ` Name: ${values.emojiName}, ID: ${values.emojiID}` : `: ${values.emojiName}`}`
  },

  async run(values, msg, client, bridge) {
    let message = await bridge.getMessage(values.message)

    let emojiID = ':' + bridge.transf(values.emojiID).trim();
    let emojiName = bridge.transf(values.emojiName).trim();
    if (emojiID == ':') {
      emojiID = ''
    }
    
    let user;
    if (values.user.type == 'me') {
      user = `@me`
    } else {
      user = await bridge.getUser(values.user)
      user = await user
      user = user.id
    }
    
    await message.deleteReaction(`${emojiName}${emojiID}`, user);
  },
};
