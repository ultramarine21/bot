module.exports = {
  data: {
    name: "Get User Info",
  },
  category: "Users",
  aliases: ["Store User Info", "Store Member Info"],
  UI: [
    {
      element: "userInput",
      storeAs: "user"
    },
    "-",
    {
      element: "typedDropdown",
      storeAs: "get",
      name: "Get",
      choices: {
        name: { name: "Name", category: "Basic Info" },
        username: { name: "Username" },
        id: { name: "ID" },

        avatarURL: { name: "Avatar URL", category: "Assets" },
        bannerURL: { name: "Banner URL" },
        accentColor: { name: "Accent Color" },

        tag: { name: "Server Tag", category: "Tag" },
        badge: { name: "Server Badge" },
        badgeURL: { name: "Server Badge URL" },
        associatedServerID: { name: "Associated Server ID" },


        createdAt: { name: "Creation Timestamp", category: "Misc" },
        flags: { name: "Flags" },
        lastDM: { name: "Last DM Received" },
        bot: { name: "Is Bot?" },
      },
    },
    "-",
    {
      element: "store",
      name: "Store As",
      storeAs: "store"
    }
  ],

  compatibility: ["Any"],

  subtitle: (values, constants, thisAction) => {
    return `${thisAction.UI.find(e => e.element == 'typedDropdown').choices[values.get.type].name} of ${constants.user(values.user)} - Store As: ${constants.variable(values.store)}`
  },

  async run(values, message, client, bridge) {
    var user = await bridge.getUser(values.user);

    let output;
    switch (values.get.type) {
      case "name":
        output = user.globalName || user.username;
        break;
      case "avatarURL":
        output = await user.avatarURL();
        break;
      case "createdAt":
        output = user.createdAt.getTime();
        break;
      case "accentColor":
        output = (await client.rest.users.get(user.id)).accentColor.toString(16);
        break
      case "bannerURL":
        let restUser = await client.rest.users.get(user.id);
        output = restUser.bannerURL();
        break
      case "lastDM":
        let channel = await user.createDM();
        let messages = await channel.getMessages({ limit: 50 });
        output = messages.filter(m => m.author.id == user.id)[0];
        break
      case "tag":
        output = user.clan.tag;
        break
      case "badge":
        output = user.clan.badge;
        break
      case "badgeURL":
        output = user.clan.badgeURL;
        break
      case "associatedServerID":
        output = user.clan.identityGuildID;
        break
      default:
        output = user[values.get.type];
        break
    }


    bridge.store(values.store, output);
  },
};
