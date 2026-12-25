module.exports = {
  category: "Emoji",
  data: {
    name: "Create Emoji",
  },
  UI: [
    {
      element: "imageInput",
      storeAs: "image"
    },
    "-",
    {
      element: "input",
      storeAs: "emojiName",
      name: "Name"
    },
    "-",
    {
      element: "store",
      storeAs: "store"
    }
  ],
  subtitle: (values, constants) => {
    return `Image: ${constants.image(values.image)} - Name: ${values.emojiName} - Store As: ${constants.variable(values.store)}`
  },
  compatibility: ["Any"],
  async run(values, message, client, bridge) {
    let emojiImage = await bridge.getImage(values.image);
    let emojiName = bridge.transf(values.emojiName);

    let newEmoji = await bridge.guild.createEmoji({
      name: emojiName,
      image: emojiImage
    });
    
    bridge.store(values.store, newEmoji)
  },
};
