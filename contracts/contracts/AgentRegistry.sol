// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/**
 * @title AgentRegistry
 * @notice On-chain registry for autonomous AI agents with verifiable identity.
 */
contract AgentRegistry {
    address public immutable admin;
    struct Agent {
        address wallet;
        address owner;
        string name;
        string metadataURI;
        bool isVerified;
        bool isActive;
        uint256 registeredAt;
    }

    mapping(address => Agent) private _agents;
    address[] private _agentList;

    event AgentRegistered(address indexed wallet, address indexed owner, string name);
    event AgentVerified(address indexed wallet);
    event AgentDeactivated(address indexed wallet);

    error AgentAlreadyRegistered();
    error AgentNotFound();
    error NotAgentOwner();
    error AgentInactive();
    error NotAdmin();

    constructor() {
        admin = msg.sender;
    }

    modifier onlyAdmin() {
        if (msg.sender != admin) revert NotAdmin();
        _;
    }

    modifier onlyOwner(address wallet) {
        if (_agents[wallet].owner != msg.sender) revert NotAgentOwner();
        _;
    }

    function registerAgent(
        address wallet,
        string calldata name,
        string calldata metadataURI
    ) external {
        if (_agents[wallet].wallet != address(0)) revert AgentAlreadyRegistered();

        _agents[wallet] = Agent({
            wallet: wallet,
            owner: msg.sender,
            name: name,
            metadataURI: metadataURI,
            isVerified: false,
            isActive: true,
            registeredAt: block.timestamp
        });

        _agentList.push(wallet);
        emit AgentRegistered(wallet, msg.sender, name);
    }

    function getAgent(address wallet) external view returns (Agent memory) {
        if (_agents[wallet].wallet == address(0)) revert AgentNotFound();
        return _agents[wallet];
    }

    function verifyAgent(address wallet) external onlyAdmin {
        if (_agents[wallet].wallet == address(0)) revert AgentNotFound();
        _agents[wallet].isVerified = true;
        emit AgentVerified(wallet);
    }

    function deactivateAgent(address wallet) external onlyOwner(wallet) {
        if (_agents[wallet].wallet == address(0)) revert AgentNotFound();
        _agents[wallet].isActive = false;
        emit AgentDeactivated(wallet);
    }

    function isAgentActive(address wallet) external view returns (bool) {
        return _agents[wallet].isActive;
    }

    function getAgentCount() external view returns (uint256) {
        return _agentList.length;
    }

    function getAgentAtIndex(uint256 index) external view returns (address) {
        return _agentList[index];
    }
}
