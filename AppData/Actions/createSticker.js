module.exports = {
  category: "Stickers",
  data: {
    name: "Create Sticker",
  },
  UI: [
    {
      element: "imageInput",
      storeAs: "image"
    },
    "-",
    {
      element: "input",
      storeAs: "stickerName",
      name: "Name"
    },
    "_",
    {
      element: "largeInput",
      storeAs: "description",
      name: "Description"
    },
    "_",
    {
      element: "largeInput",
      storeAs: "tags",
      name: "Search Aliases"
    },
    "-",
    {
      element: "store",
      storeAs: "store"
    }
  ],
  subtitle: (values, constants) => {
    return `Image: ${constants.image(values.image)} - Name: ${values.stickerName} - Store As: ${constants.variable(values.store)}`
  },
  compatibility: ["Any"],
  async run(values, message, client, bridge) {
    let file = await bridge.getImage(values.image);
    let name = bridge.transf(values.stickerName);
    let description = bridge.transf(values.description);
    let tags = bridge.transf(values.tags);

    let newSticker = await bridge.guild.createSticker({
      name,
      file,
      description,
      tags
    });
    
    bridge.store(values.store, newSticker)
  },
};
