const hre = require("hardhat");
const fs = require("fs");
const path = require("path");

async function main() {
  const [deployer] = await hre.ethers.getSigners();
  console.log("Deploying with account:", deployer.address);

  const AgentRegistry = await hre.ethers.getContractFactory("AgentRegistry");
  const agentRegistry = await AgentRegistry.deploy();
  await agentRegistry.waitForDeployment();
  const agentRegistryAddress = await agentRegistry.getAddress();
  console.log("AgentRegistry deployed to:", agentRegistryAddress);

  const PermissionManager = await hre.ethers.getContractFactory("PermissionManager");
  const permissionManager = await PermissionManager.deploy();
  await permissionManager.waitForDeployment();
  const permissionManagerAddress = await permissionManager.getAddress();
  console.log("PermissionManager deployed to:", permissionManagerAddress);

  const Escrow = await hre.ethers.getContractFactory("Escrow");
  const escrow = await Escrow.deploy();
  await escrow.waitForDeployment();
  const escrowAddress = await escrow.getAddress();
  console.log("Escrow deployed to:", escrowAddress);

  const Reputation = await hre.ethers.getContractFactory("Reputation");
  const reputation = await Reputation.deploy();
  await reputation.waitForDeployment();
  const reputationAddress = await reputation.getAddress();
  console.log("Reputation deployed to:", reputationAddress);

  const addresses = {
    AgentRegistry: agentRegistryAddress,
    PermissionManager: permissionManagerAddress,
    Escrow: escrowAddress,
    Reputation: reputationAddress,
    network: hre.network.name,
    chainId: (await hre.ethers.provider.getNetwork()).chainId.toString(),
    deployer: deployer.address,
    deployedAt: new Date().toISOString(),
  };

  const outDir = path.join(__dirname, "..", "deployments");
  fs.mkdirSync(outDir, { recursive: true });
  fs.writeFileSync(
    path.join(outDir, `${hre.network.name}.json`),
    JSON.stringify(addresses, null, 2)
  );

  // Copy ABIs to shared location
  const abiDir = path.join(__dirname, "..", "abis");
  fs.mkdirSync(abiDir, { recursive: true });

  const contractNames = ["AgentRegistry", "PermissionManager", "Escrow", "Reputation"];
  for (const name of contractNames) {
    const artifact = await hre.artifacts.readArtifact(name);
    fs.writeFileSync(
      path.join(abiDir, `${name}.json`),
      JSON.stringify({ abi: artifact.abi, address: addresses[name] }, null, 2)
    );
  }

  console.log("\nDeployment complete. Addresses saved to deployments/");
  console.log(JSON.stringify(addresses, null, 2));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
