const { PublicThreadChannel } = require("oceanic.js");

module.exports = {
  data: { name: "Get Thread Info" },
  aliases: ["First Thread Forum Post Message", "Store Thread Info", "Get Forum Post Info", "Get Forum Info"],
  category: "Threads",
  UI: [
    {
      element: "channel",
      storeAs: "thread",
      excludeUsers: true,
      name: "Thread"
    },
    "-",
    {
      element: "typedDropdown",
      storeAs: "get",
      name: "Get",
      choices: {
        name: { name: "Title", category: "Basic Info" },
        id: { name: "ID" },
        owner: { name: "Owner" },
        createdAt: { name: "Creation Timestamp" },

        parentMessage: { name: "Starter Message", category: "Messages" },
        messageCount: { name: "Message Count" },
        messages: { name: "Messages" },

        members: { name: "Members", category: "Members" },
        memberCount: { name: "Member Count" },

        archived: { name: "Is Archived?", category: "Archive" },
        archivedTimestamp: { name: "Archived Timestamp" },
        autoArchiveDuration: { name: "Auto Archive Duration (Minutes)" },

        appliedTags: { name: "Applied Tags", category: "Misc" },
        parent: { name: "Parent" },
        locked: { name: "Is Locked?" },
        type: { name: "Type" }
      }
    },
    "-",
    {
      element: "store",
      storeAs: "store"
    }
  ],

  subtitle: (values, constants, thisAction) => {
    return `${thisAction.UI.find(e => e.element == 'typedDropdown').choices[values.get.type].name} of ${constants.channel(values.thread)} - Store As: ${constants.variable(values.store)}`
  },

  compatibility: ["Any"],

  async run(values, message, client, bridge) {
    /**
     * @type {PublicThreadChannel}
     */
    let thread = await bridge.getChannel(values.thread)

    let output;
    let specificOutputs = ["type", "owner", "parentMessage", "messages",
      "archived", "archivedTimestamp", "autoArchiveDuration",
      "locked"];

    if (specificOutputs.includes(values.get.type)) {
      switch (values.get.type) {
        case 'type':
          let threadTypes = {
            10: "Announcement Thread",
            12: "Private Thread",
            11: "Public Thread"
          }
          output = threadTypes[thread.type];
          break
        case 'owner':
          output = bridge.getUser({ type: 'id', value: thread.ownerID });
          break
        case 'parentMessage':
          output = await thread.getMessage(thread.id);
          break
        case 'messages':
          output = await thread.getMessages({ limit: Infinity })
          break
        case 'members':
          output = await thread.getThreadMembers();
          break
        case 'tags':
          let threadTags = (await client.rest.channels.get(thread.id)).appliedTags
          output = threadTags;
          break
        case 'archived':
          output = thread.threadMetadata.archived;
          break
        case 'archivedTimestamp':
          output = thread.threadMetadata.archiveTimestamp.getTime();
          break
        case 'autoArchiveDuration':
          output = thread.threadMetadata.autoArchiveDuration;
          break
        case 'locked':
          output = thread.threadMetadata.locked;
          break
      }
    } else {
      output = thread[values.get.type];
    }

    bridge.store(values.store, output)
  },
};
