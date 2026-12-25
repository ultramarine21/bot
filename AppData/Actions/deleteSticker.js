module.exports = {
  category: "Stickers",
  data: {
    name: "Delete Sticker",
  },
  UI: [
    {
      element: "variable",
      name: "Sticker",
      storeAs: "sticker"
    }
  ],
  subtitle: (data, constants) => {
    return `Sticker: ${constants.variable(data.sticker)}`
  },
  compatibility: ["Any"],
  async run(values, message, client, bridge) {
    let sticker = bridge.get(values.sticker);
    await bridge.deleteSticker(sticker.id)
  },
};