module.exports = {
  category: "Actions",
  aliases: ["Race Actions", "Concurrent Actions Competition", "Which Is Faster", "Faster Actions", "Folders Actions", "Contain Actions", "Run Actions And& Race Them", "Which actions are faster?"],
  data: {
    name: "Race",
    await: true,
  },
  UI: [
    {
      element: "menu",
      name: "Racing Actions",
      storeAs: "actions",
      types: {
        actions: "Actions"
      },
      max: 999,
      UItypes: {
        actions: {
          name: "Actions",
          preview: "`${option.data.actions.length} Actions`",
          data: { actions: [] },
          UI: [
            {
              element: "actions",
              storeAs: "actions",
              name: "Actions",
              large: true
            },
            "-",
            {
              element: "actions",
              name: "If The Actions Above Win The Race, Run",
              storeAs: "winningScenario"
            }
          ]
        }
      }
    },
    "_",
    {
      element: "toggle",
      name: "Await Racers Before Proceeeding",
      storeAs: "await",
      true: "Proceed After All",
      false: "Proceed After First"
    },
    "-",
    {
      element: "store",
      name: "Store Winner As",
      storeAs: "storeWinner"
    },
    "_",
    {
      element: "store",
      name: "Store Order Of Winners As",
      storeAs: "storeOrder"
    },
  ],
  subtitle: (values, constants) => {
    return `${values.actions.length} Racers • ${values.await ? "Proceed After All" : "Proceed After First"} • Store Winner As: ${constants.variable(values.storeWinner)}`
  },
  compatibility: ["Any"],
  async run(values, message, client, bridge) {
    let finishedActions = [];
    let promises = [];
    let resolved;
    let resolveMega = () => { };
    for (let racerIndex in values.actions) {
      let racer = values.actions[racerIndex];
      promises.push(bridge.runner(racer.data.actions).then(async () => {
        finishedActions.push(racerIndex);
        if (finishedActions.length == 1) {
          bridge.store(values.storeWinner, racerIndex);
          await bridge.runner(values.winningScenario);
          if (!values.await) {
            resolved = true;
            resolveMega();
          }
        }
      }))
    }

    if (values.await) {
      await Promise.all(promises);
      bridge.store(values.storeOrder, finishedActions);
      resolveMega();
    }



    if (resolved) return;
    await new Promise((res) => {
      resolveMega = () => {
        res();
      }
    })

  },
};
