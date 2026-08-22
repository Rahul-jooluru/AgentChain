// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/**
 * @title PermissionManager
 * @notice Programmable spending and action permissions for agents.
 */
contract PermissionManager {
    address public immutable admin;
    struct Permissions {
        uint256 spendingLimit;
        uint256 transactionLimit;
        uint256 spentTotal;
        bool isActive;
    }

    mapping(address => Permissions) private _permissions;
    mapping(address => mapping(bytes32 => bool)) private _allowedActions;

    event PermissionsSet(address indexed agent, uint256 spendingLimit, uint256 transactionLimit);
    event ActionAllowed(address indexed agent, bytes32 action);
    event SpendingRecorded(address indexed agent, uint256 amount);

    error PermissionsNotSet();
    error PermissionsInactive();
    error SpendingLimitExceeded();
    error TransactionLimitExceeded();
    error ActionNotAllowed();
    error NotAdmin();

    constructor() {
        admin = msg.sender;
    }

    modifier onlyAdmin() {
        if (msg.sender != admin) revert NotAdmin();
        _;
    }

    function setPermissions(
        address agent,
        uint256 spendingLimit,
        uint256 transactionLimit
    ) external onlyAdmin {
        _permissions[agent] = Permissions({
            spendingLimit: spendingLimit,
            transactionLimit: transactionLimit,
            spentTotal: 0,
            isActive: true
        });
        emit PermissionsSet(agent, spendingLimit, transactionLimit);
    }

    function allowAction(address agent, bytes32 action) external onlyAdmin {
        _allowedActions[agent][action] = true;
        emit ActionAllowed(agent, action);
    }

    function checkPermission(
        address agent,
        uint256 amount,
        bytes32 action
    ) external view returns (bool) {
        Permissions memory perms = _permissions[agent];
        if (!perms.isActive) return false;
        if (amount > perms.transactionLimit) return false;
        if (perms.spentTotal + amount > perms.spendingLimit) return false;
        if (!_allowedActions[agent][action]) return false;
        return true;
    }

    function recordSpending(address agent, uint256 amount) external onlyAdmin {
        Permissions storage perms = _permissions[agent];
        if (!perms.isActive) revert PermissionsInactive();
        if (amount > perms.transactionLimit) revert TransactionLimitExceeded();
        if (perms.spentTotal + amount > perms.spendingLimit) revert SpendingLimitExceeded();

        perms.spentTotal += amount;
        emit SpendingRecorded(agent, amount);
    }

    function getPermissions(address agent) external view returns (Permissions memory) {
        return _permissions[agent];
    }

    function isActionAllowed(address agent, bytes32 action) external view returns (bool) {
        return _allowedActions[agent][action];
    }
}
