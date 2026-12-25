const { ChannelTypes, Permissions, Client, OverwriteTypes } = require("oceanic.js");

module.exports = {
  category: "Channels",
  data: {
    name: "Create Forum Channel",
  },
  UI: [
    {
      element: "input",
      name: "Name",
      storeAs: "channelName",
    },
    "-",
    {
      element: "toggle",
      name: "Visibility",
      true: "Private",
      false: "Public",
      storeAs: "private"
    },
    "-",
    {
      element: "category",
      storeAs: "category",
      optional: true
    },
    "-",
    {
      element: "typedDropdown",
      storeAs: "position",
      choices: {
        unset: {name: "Default"},
        set: {name: "Custom"},
      },
      name: "Positon"
    },
    "-",
    {
      element: "largeInput",
      storeAs: "topic",
      name: "Channel Topic (Rules)"
    },
    "-",
    {
      element: "input",
      storeAs: "reason",
      name: "Reason",
      placeholder: "Optional"
    },
    "-",
        {
      element: "menu",
      storeAs: "tags",
      name: "Tags",
      types: {
        tag: "Tag"
      },
      UItypes: {
        tag: "Tag",
        data: { name: "", moderated: false },
        UI: [
          {
            element: "input",
            storeAs: "name",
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
          }
        ]
      }
    },
    "-",
    {
      element: "storage",
      name: "Store Channel As",
      storeAs: "store"
    }
  ],

  subtitle: (values, constants) => {
    return `Name: ${values.channelName} - Store As: ${constants.variable(values.store)}`
  },
  compatibility: ["Any"],

  
  /**
   * @param {Client} client
   * @returns {*}
   */
  async run(values, message, client, bridge) {
    /**
     * @type {import("oceanic.js").CreateChannelOptions}
     */
    let channelOptions = {
      name: bridge.transf(values.channelName),
      reason: values.reason ? bridge.transf(values.reason) : undefined,
      nsfw: false,
      topic: values.topic ? bridge.transf(values.topic) : undefined
    }

    if (values.position?.type == 'set') {
      channelOptions.position = bridge.transf(values.position.type)
    }
    if (values.category && values.category?.type != 'none') {
      channelOptions.parentID = (await bridge.getChannel(values.category)).id;
    }
    if (values.private == true) {
      let roleID =  bridge.guild.roles.find(r => r.position == 0).id;

      channelOptions.permissionOverwrites = [{
        deny: Permissions.VIEW_CHANNEL,
        type: OverwriteTypes.ROLE,
        id: roleID
      }];
    }
    if (values.tags && values.tags.length) {
      channelOptions.availableTags = [];
      for (let tag of values.tags) {
        channelOptions.availableTags.push({
          name: bridge.transf(tag.name),
          emoji: bridge.transf(tag.emojiName) ? {
            name: bridge.transf(tag.emojiName),
            id: bridge.transf(tag.emojiID) || null
          } : undefined,
          moderated: tag.moderated
        })
      }
    }

    let channel = await bridge.guild.createChannel(ChannelTypes.GUILD_FORUM, channelOptions);
    
    bridge.store(values.store, channel)
  },
};
