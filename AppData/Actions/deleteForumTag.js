module.exports = {
  data: {
    name: "Delete Forum Tag",
  },
  category: "Channels",
  UI: [
    {
      element: "channel",
      storeAs: "channel",
      name: "Forum"
    },
    "-",
    {
      element: "var",
      storeAs: "tag",
      name: "Tag",
      additionalOptions: {
        name: "Name",
        id: "ID"
      }
    },
    "-",
    {
      element: "input",
      storeAs: "reason",
      name: "Reason",
      placeholder: "Optional"
    }
  ],
  subtitle: (values, constants) => {
    let tag;
    if (values.tag.type == 'name') {
      tag = `"${values.tag.value}"`
    } else if (values.tag.type == 'id') {
      tag = `ID: ${values.tag.value}`
    } else {
      tag = constants.varible(values.tag);
    }
    return `Delete Tag (${tag}) From ${constants.channel(values.channel)}`
  },
  compatibility: ["Any"],
  async run(values, message, client, bridge) {
    let channel = await bridge.getChannel(values.channel);
    let tag;
    if (values.tag.type == 'name') {
      tag = channel.availableTags.find(tag => tag.name == bridge.transf(values.tag.value))
    } else if (values.tag.type == 'id') {
      tag = channel.availableTags.find(tag => tag.id == bridge.transf(values.tag.value));
    } else {
      tag = bridge.get(values.tag)
    }
    let newTags = channel.availableTags.find(t => t.id != tag.id);
    await client.rest.channels.edit(channel.id, {
      availableTags: newTags
    })
  },
};
