module.exports = {
  category: "Reactions",
  data: { name: "Add Reaction" },
  UI: [
    {
      element: "message",
      storeAs: "message",
      name: "Message"
    },
    "-",
    {
      element: "inputGroup",
      nameSchemes: ["Emoji Name", "Emoji ID"],
      storeAs: ["emojiName", "emojiID"],
      placeholder: ["Can Also Be An Emoji", "Optional"]
    }
  ],


  compatibility: ["Any"],

  subtitle: (values, constants) => {
    return `Add To ${constants.message(values.message)} - Emoji${values.emojiID ? ` Name: ${values.emojiName}, ID: ${values.emojiID}` : `: ${values.emojiName}`}`
  },

  async run(values, msg, client, bridge) {
    let message = await bridge.getMessage(values.message);

    let emojiID = ':' + bridge.transf(values.emojiID).trim();
    let emojiName = bridge.transf(values.emojiName).trim();
    
    if (emojiID == ':') {
      emojiID = ''
    }
    
    await message.createReaction(`${emojiName}${emojiID}`);
  },
};
