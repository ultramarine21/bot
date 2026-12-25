module.exports = {
  category: "Stickers",
  data: { name: "Get Sticker Info" },
  UI: [
    {
      element: "variable",
      name: "Sticker",
      storeAs: "sticker"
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

        tags: { name: "Tags", category: "Search Relevance" },
        description: { name: "Description" },
        sortValue: { name: "Sort Value" },
        
        format: { name: "Format", category: "Misc" },
        available: { name: "Is Available?" },
        type: { name: "Type" },
      }
    },
    "-",
    {
      element: "store",
      storeAs: "store"
    }
  ],

  subtitle: (values, constants, thisAction) => {
    return `${thisAction.UI.find(e => e.element == 'typedDropdown').choices[values.get.type].name} of ${constants.variable(values.sticker)} - Store As: ${constants.variable(values.store)}`
  },

  async run(values, message, client, bridge) {
    let sticker = bridge.get(values.sticker);

    let output;
    let specificOutputs = ["imageURL", "roles", "format"];

    if (specificOutputs.includes(values.get.type)) {
      switch (values.get) {
        case 'imageURL':
          output = `https://cdn.discordapp.com/stickers/${sticker.id}.png?size=512&quality=lossless`
          break
        case 'roles':
          output = sticker.roles.map(r => bridge.guild.roles.get(r))
          break
        case "format":
          output = require('oceanic.js').Constants.StickerFormatTypes[sticker.formatType];
          break
      }
    } else {
      output = sticker[values.get.type];
    }

    bridge.store(values.store, output)
  },
};
