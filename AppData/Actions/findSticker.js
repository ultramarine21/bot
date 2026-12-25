module.exports = {
  category: "Stickers",
  data: { name: "Find Sticker" },
  UI: [
    {
      element: "dropdown",
      name: "Find Sticker By",
      storeAs: "method",
      extraField: "value",
      choices: [
        {
          name: "Name",
          field: true,
          placeholder: "Sticker Name"
        },
        {
          name: "ID",
          field: true,
          placeholder: "Sticker ID"
        }
      ]
    },
    "-",
    {
      element: "store",
      storeAs: "store",
      name: "Store Sticker As"
    }
  ],
  subtitle: (data, constants) => {
    return `Find By ${data.method} (${data.value || "Blank"}) - Store As ${constants.variable(data.store)}`
  },
  async run(values, message, client, bridge) {
    let stickers = await bridge.guild.getStickers();

    let matchValue;
    let toMatch = bridge.transf(values.value)

    if (values.method == 'Sticker Name') {
      matchValue = 'name'
    } else {
      matchValue = 'id'
    }

    bridge.store(values.store, stickers.filter(sticker => sticker[matchValue] == toMatch)[0])
  },
};
