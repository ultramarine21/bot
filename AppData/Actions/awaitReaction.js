module.exports = {
  category: "Reactions",
  data: {
    name: "Await Reaction",
    stopAwaitingAfter: "60"
  },
  UI: [
    {
      element: "variableInsertion",
      storeAs: "message",
      name: "Await On Message",
      also: {
        command: "Command Message",
        anyMsg: "Any Message In Command Channel"
      },
      and: {
        command: false,
        anyMsg: false
      }
    },
    "_",
    {
      element: "userInput",
      storeAs: "user",
      name: "From User",
      also: {
        any: "Any"
      },
      and: {
        any: false
      }
    },
    "-",
    {
      element: "input",
      storeAs: "stopAwaitingAfter",
      name: "Stop Awaiting After (Seconds)",
      placeholder: "Number • Leave blank to never stop",
    },
    "_",
    {
      element: "toggle",
      storeAs: "oneTime",
      name: "One-Time Only"
    },
    "-",
    {
      element: "inputGroup",
      nameSchemes: ["Must Match Emoji Name", "Must Match Emoji ID"],
      storeAs: ["emojiName", "emojiID"],
      placeholder: ["Optional", "Optional"]
    },
    "-",
    {
      element: "store",
      storeAs: "reaction",
      name: "Store Reaction As"
    },
    "_",
    {
      name: "Once Reacted, Run",
      element: "actions",
      storeAs: "actions"
    },
    "-",
    {
      element: "menu",
      max: 1,
      name: "Timeout",
      storeAs: "timeout",
      types: {
        timeout: "Timeout"
      },
      UItypes: {
        timeout: {
          name: "Timeout",
          inheritData: true,
          data: {},
          preview: "`${option.data.timeoutActions?.length || 0} Actions`",
          height: 330,
          UI: [
            {
              element: "actions",
              storeAs: "timeoutActions",
              name: "Timeout Actions",
            }
          ]
        }
      }
    }
  ],

  compatibility: ["Text"],

  subtitle: (data, constants) => {
    let message;
    if (data.message.type == 'command') {
      message = 'Command Message'
    } else if (data.message.type == 'anyMsg') {
      message = 'Any Message In Command Channel'
    } else {
      message = constants.variable(data.message)
    }

    let user;
    if (data.user.type == 'any') {
      user = 'Anyone'
    } else {
      user = constants.user(data.user)
    }

    return `On Message: ${message} - Await From ${user}`
  },

  async run(values, msg, client, bridge) {
    let actions = bridge.runner;
    let ran = false;

    const handleReaction = async (message, reactor, fullReaction) => {
      let reaction = fullReaction.emoji;
      let matchesEmoji = true;
      let matchesTarget = false;
      let matchesMessage = false;

      if (values.message.type == 'anyMsg') {
        matchesMessage = true;
      } else if (values.message.type == 'command') {
        matchesMessage = message.id == msg.id
      } else {
        matchesMessage = message.id == bridge.get(values.message).id
      }

      if (values.user.type == 'any') {
        matchesTarget = true;
      } else {
        let user = await bridge.getUser(values.user);
        matchesTarget = user.id == msg.author.id;
      }

      if (values.emojiName.trim() != '') {
        matchesEmoji = reaction.name == bridge.transf(values.emojiName);
        if (values.emojiID.trim() != '') {
          matchesEmoji = reaction.id == bridge.transf(values.emojiID) && matchesEmoji
        }
      }

      let Reaction = {
        emoji: reaction.name,
        emojiID: reaction.id,
        author: reactor,
        message
      }


      if (matchesTarget && matchesEmoji && matchesMessage && (values.oneTime ? !ran : true)) {
        ran = true;
        actions(values.actions);
        bridge.store(values.reaction, Reaction);
      }
    };

    client.on("messageReactionAdd", handleReaction);

    if (values.stopAwaitingAfter) {
      setTimeout(() => {
        client.off("messageReactionAdd", handleReaction);
        if (!ran && values.timeout[0] && values.timeoutActions) {
          actions(values.timeoutActions)
        }
      }, parseFloat(values.stopAwaitingAfter) * 1000);
    }
  },
};
