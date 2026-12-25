module.exports = {
  data: {
    name: "Delete Tag",
  },
  category: "Channels",
  UI: [
    {
      element: "var",
      storeAs: "tag",
      additionalOptions: {
        name: "Name"
      }
    },
  ],
  subtitle: (data) => {
    return `${data.path} - Content: ${data.content}`
  },
  compatibility: ["Any"],
  run(values, message, client, bridge) {
    let tag = bridge.get(values.tag);
    let channel = bridge.getChannel(values.channel);
  },
};
