module.exports = {
  data: {
    name: "Sync Channel Permissions",
  },
  category: "Channels",
  UI: [
    {
      element: "channel",
      name: "Sync Permissions From",
      storeAs: "from"
    },
    "_",
    {
      element: "channel",
      name: "Apply Permissions To",
      storeAs: "to"
    }
  ],
  subtitle: (values, constants) => {
    return `From ${constants.channel(values.from)} To ${constants.channel(values.to)}`
  },
  async run(values, message, client, bridge) {
    let fromChannel = await bridge.getChannel(values.from);
    let toChannel = await bridge.getChannel(values.to);

    if (!fromChannel || !toChannel) return;

    // Remove all existing overwrites from the target channel
    for (const [id] of toChannel.permissionOverwrites) {
      await toChannel.deletePermission(id).catch(() => {});
    }

    // Copy overwrites from source to target
    for (const [id, overwrite] of fromChannel.permissionOverwrites) {
      await toChannel.editPermission(
        id,
        overwrite.allow,
        overwrite.deny,
        overwrite.type
      ).catch(() => {});
    }
  },
};
