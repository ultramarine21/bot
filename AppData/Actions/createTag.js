module.exports = {
  data: {
    name: "Create Tag",
  },
  category: "Channels",
  UI: [
    {
      element: "channel",
      storeAs: "channel",
    },
    "-",
    {
      element: "input",
      storeAs: "_name",
      placeholder: "Tag Name"
    },
    "-",
    {
      element: "inputGroup",
      storeAs: ["emojiName", "emojiID"],
      nameSchemes: ["Emoji Name", "Emoji ID"],
    },
    "-",
    {
      element: "toggle",
      name: "Moderator Only",
      storeAs: "moderated"
    },
    "-",
    {
      element: "store",
      storeAs: "store"
    }
  ],
  subtitle: (values, constants) => {
    return `Create "${values._name}" in ${constants.channel(values.channel)} - Store As: ${constants.variable(values.store)}`
  },
  compatibility: ["Any"],
  async run(values, message, client, bridge) {
    const name = bridge.transf(values._name);
    const emojiName = bridge.transf(values.emojiName);
    const emojiID = bridge.transf(values.emojiID);

    const tag = {
      name,
      moderated: values.moderated ?? false
    };

    if (emojiName || emojiID) {
      tag.emoji = {
        name: emojiName || undefined,
        id: emojiID || undefined
      };
    }

    const channel = await bridge.getChannel(values.channel);

    if (!channel || channel.type !== 15) {
      return bridge.missing("The selected channel is not a Forum Channel.");
    }

    const existingTags = channel.availableTags ?? [];

    existingTags.push(tag);

    const updatedChannel = await client.rest.channels.edit(channel.id, {
      availableTags: existingTags
    });

    const finalTag = updatedChannel.availableTags?.find(t => t.name === name);
    bridge.store(values.store, finalTag);
  },
};