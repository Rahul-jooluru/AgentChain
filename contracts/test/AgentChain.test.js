const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("AgentRegistry", function () {
  let registry;
  let owner, agent, other;

  beforeEach(async function () {
    [owner, agent, other] = await ethers.getSigners();
    const AgentRegistry = await ethers.getContractFactory("AgentRegistry");
    registry = await AgentRegistry.deploy();
    await registry.waitForDeployment();
  });

  it("should register an agent", async function () {
    await registry.connect(owner).registerAgent(
      agent.address,
      "SecurityAgent",
      "ipfs://demo"
    );

    const registered = await registry.getAgent(agent.address);
    expect(registered.name).to.equal("SecurityAgent");
    expect(registered.isActive).to.be.true;
    expect(registered.isVerified).to.be.false;
  });

  it("should verify an agent", async function () {
    await registry.connect(owner).registerAgent(agent.address, "TestAgent", "");
    await registry.verifyAgent(agent.address);

    const registered = await registry.getAgent(agent.address);
    expect(registered.isVerified).to.be.true;
  });

  it("should restrict verification to the registry admin", async function () {
    await registry.connect(owner).registerAgent(agent.address, "TestAgent", "");
    await expect(registry.connect(other).verifyAgent(agent.address)).to.be.revertedWithCustomError(registry, "NotAdmin");
  });

  it("should deactivate an agent", async function () {
    await registry.connect(owner).registerAgent(agent.address, "TestAgent", "");
    await registry.connect(owner).deactivateAgent(agent.address);

    expect(await registry.isAgentActive(agent.address)).to.be.false;
  });

  it("should revert on duplicate registration", async function () {
    await registry.connect(owner).registerAgent(agent.address, "TestAgent", "");
    await expect(
      registry.connect(other).registerAgent(agent.address, "Duplicate", "")
    ).to.be.revertedWithCustomError(registry, "AgentAlreadyRegistered");
  });
});

describe("PermissionManager", function () {
  let permissions;
  let agent;

  beforeEach(async function () {
    [, agent] = await ethers.getSigners();
    const PermissionManager = await ethers.getContractFactory("PermissionManager");
    permissions = await PermissionManager.deploy();
    await permissions.waitForDeployment();
  });

  it("should set and check permissions", async function () {
    const HIRE_ACTION = ethers.id("hire_agent");
    await permissions.setPermissions(agent.address, ethers.parseEther("10"), ethers.parseEther("5"));
    await permissions.allowAction(agent.address, HIRE_ACTION);

    const allowed = await permissions.checkPermission(
      agent.address,
      ethers.parseEther("2"),
      HIRE_ACTION
    );
    expect(allowed).to.be.true;
  });

  it("should reject over-limit spending", async function () {
    const HIRE_ACTION = ethers.id("hire_agent");
    await permissions.setPermissions(agent.address, ethers.parseEther("5"), ethers.parseEther("2"));
    await permissions.allowAction(agent.address, HIRE_ACTION);

    const allowed = await permissions.checkPermission(
      agent.address,
      ethers.parseEther("3"),
      HIRE_ACTION
    );
    expect(allowed).to.be.false;
  });

  it("should restrict policy changes to the permission admin", async function () {
    await expect(permissions.connect(agent).setPermissions(agent.address, 1, 1)).to.be.revertedWithCustomError(permissions, "NotAdmin");
  });
});

describe("Escrow", function () {
  let escrow;
  let requester, provider;

  beforeEach(async function () {
    [requester, provider] = await ethers.getSigners();
    const Escrow = await ethers.getContractFactory("Escrow");
    escrow = await Escrow.deploy();
    await escrow.waitForDeployment();
  });

  it("should create, deposit, complete, and release payment", async function () {
    const amount = ethers.parseEther("0.5");

    await escrow.connect(requester).createTask(provider.address, amount);
    await escrow.connect(requester).deposit(1, { value: amount });
    await escrow.connect(provider).markCompleted(1);
    await escrow.connect(requester).releasePayment(1);

    const task = await escrow.getTask(1);
    expect(task.status).to.equal(3); // Released
  });

  it("should refund deposited funds", async function () {
    const amount = ethers.parseEther("0.5");

    await escrow.connect(requester).createTask(provider.address, amount);
    await escrow.connect(requester).deposit(1, { value: amount });
    await escrow.connect(requester).refund(1);

    const task = await escrow.getTask(1);
    expect(task.status).to.equal(4); // Refunded
  });

  it("should refund only the requested task amount", async function () {
    const amount = ethers.parseEther("0.5");
    await escrow.connect(requester).createTask(provider.address, amount);
    await escrow.connect(requester).deposit(1, { value: amount });
    await escrow.connect(requester).createTask(provider.address, amount);
    await escrow.connect(requester).deposit(2, { value: amount });
    await escrow.connect(requester).refund(1);
    expect((await escrow.getTask(2)).status).to.equal(1); // Deposited
  });
});

describe("Reputation", function () {
  let reputation;
  let agent;

  beforeEach(async function () {
    [, agent] = await ethers.getSigners();
    const Reputation = await ethers.getContractFactory("Reputation");
    reputation = await Reputation.deploy();
    await reputation.waitForDeployment();
  });

  it("should record task completion", async function () {
    await reputation.recordTaskCompletion(agent.address);
    const rep = await reputation.getReputation(agent.address);
    expect(rep.completedTasks).to.equal(1);
    expect(rep.score).to.be.gt(0);
  });

  it("should record ratings", async function () {
    await reputation.recordRating(agent.address, 5);
    const avg = await reputation.getAverageRating(agent.address);
    expect(avg).to.equal(500);
  });

  it("should reject invalid ratings", async function () {
    await expect(reputation.recordRating(agent.address, 0)).to.be.revertedWithCustomError(
      reputation,
      "InvalidRating"
    );
  });

  it("should restrict reputation writes to the reputation admin", async function () {
    const [, , other] = await ethers.getSigners();
    await expect(reputation.connect(other).recordTaskCompletion(agent.address)).to.be.revertedWithCustomError(reputation, "NotAdmin");
  });
});
