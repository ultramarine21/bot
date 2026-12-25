module.exports = {
  category: "Emoji",
  data: { name: "Get Emoji Info" },
  UI: [
    {
      element: "variable",
      name: "Emoji",
      storeAs: "emoji"
    },
    "-",
    {
      element: "typedDropdown",
      name: "Get",
      storeAs: "get",
      choices: {
        name: { name: "Name", category: "Basic Info" },
        user: { name: "Author" },
        id: { name: "ID" },
        roles: { name: "Roles" },
        
        animated: { name: "Is Animated?", category: "Misc" },
        available: { name: "Is Available?" },
        requireColons: { name: "Requires Colons?" },
        imageURL: { name: "Image URL" },
      }
    },
    "-",
    {
      element: "store",
      storeAs: "store"
    }
  ],

  subtitle: (values, constants, thisAction) => {
    return `${thisAction.UI.find(e => e.element == 'typedDropdown').choices[values.get.type].name} of ${constants.variable(values.emoji)} - Store As: ${constants.variable(values.store)}`
  },

  async run(values, message, client, bridge) {
    let emoji = bridge.get(values.emoji);

    let output;
    let specificOutputs = ["imageURL", "roles"];

    if (specificOutputs.includes(values.get.type)) {
      switch (values.get) {
        case 'imageURL':
          output = `https://cdn.discordapp.com/emojis/${emoji.id}.png?size=512&quality=lossless`
          break
        case 'roles':
          output = emoji.roles.map(r => bridge.guild.roles.get(r))
          break
      }
    } else {
      output = emoji[values.get.type];
    }

    bridge.store(values.store, output)
  },
};
