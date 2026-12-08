# Config schema for `CATTLE_TEST_CONFIG`

Generated from the Go config structs in `tests/`, `shepherd/` and `tfp-automation/`. Each section is one top-level key of the test config YAML. Nested structs are expanded to two levels. Companion to [`test-run-requirements.md`](test-run-requirements.md).

How to read the columns:

- **Default**: value from the struct's `default:` tag (applied by shepherd when the field is absent).
- **omitempty**: field is optional in serialisation. This is a hint, not proof that the test works without it. Fields with no default and no omitempty are *probably* needed when the key is used.
- **Required by defaults**: `<required>` placeholders in the `defaults/*.yaml` files, which `VerifyCattleConfig` enforces.

## `rancher`

Go type: `shepherd/clients/rancher.Config` · loaded by test packages: 111 (e.g. `actions/charts`, `actions/uiplugins`, `validation/auth/kubeapiauth`, `validation/auth/kubeconfigs`)

Required by defaults files: `rancher.adminPassword`, `rancher.adminToken`, `rancher.host`

| Field | Type | Default | omitempty |
|---|---|---|---|
| `host` | `string` |  |  |
| `adminToken` | `string` |  |  |
| `adminPassword` | `string` |  |  |
| `insecure` | `*bool` | `true` |  |
| `cleanup` | `*bool` | `true` |  |
| `caFile` | `string` | `""` |  |
| `caCerts` | `string` | `""` |  |
| `clusterName` | `string` | `""` |  |
| `shellImage` | `string` | `""` |  |
| `rancherCLI` | `bool` | `false` |  |

## `rancher`

Go type: `actions/cli.CLAISettings` · loaded by test packages: 111 (e.g. `actions/charts`, `actions/uiplugins`, `validation/auth/kubeapiauth`, `validation/auth/kubeconfigs`)

Required by defaults files: `rancher.adminPassword`, `rancher.adminToken`, `rancher.host`

| Field | Type | Default | omitempty |
|---|---|---|---|
| `rancherCLAI` | `bool` |  |  |

## `terraform`

Go type: `tfp-automation/config.TerraformConfig` · loaded by test packages: 59 (e.g. `validation/auth/kubeconfigs`, `validation/auth/provider/activedirectory`, `validation/auth/provider/keycloakoidc`, `validation/auth/provider/keycloaksaml`)

Required by defaults files: `terraform.airgapBastion`, `terraform.awsConfig.ami`, `terraform.awsConfig.awsInstanceType`, `terraform.awsConfig.awsRootSize`, `terraform.awsConfig.awsUser`, `terraform.awsConfig.awsVolumeType`, `terraform.azureConfig.keyPath`, `terraform.azureConfig.resourceGroup`, `terraform.googleConfig.keyPath`, `terraform.proxy.proxyBastion`, `terraform.standalone.chartVersion`, `terraform.standalone.k3sVersion` …

| Field | Type | Default | omitempty |
|---|---|---|---|
| `awsConfig` | `aws.Config` |  | yes |
| `awsConfig.ami` | `string` |  | yes |
| `awsConfig.awsInstanceType` | `string` |  | yes |
| `awsConfig.armAMI` | `string` |  | yes |
| `awsConfig.armInstanceType` | `string` |  | yes |
| `awsConfig.awsKeyName` | `string` |  | yes |
| `awsConfig.awsVolumeType` | `string` |  | yes |
| `awsConfig.awsRootSize` | `int64` |  | yes |
| `awsConfig.awsSecurityGroupNames` | `[]string` |  | yes |
| `awsConfig.awsSecurityGroups` | `[]string` |  | yes |
| `awsConfig.awsSubnetID` | `string` |  | yes |
| `awsConfig.awsSubnets` | `[]string` |  | yes |
| `awsConfig.awsVpcID` | `string` |  | yes |
| `awsConfig.awsVpcIP` | `string` |  | yes |
| `awsConfig.awsRoute53Zone` | `string` |  | yes |
| `awsConfig.awsZoneLetter` | `string` |  | yes |
| `awsConfig.clusterCIDR` | `string` |  | yes |
| `awsConfig.serviceCIDR` | `string` |  | yes |
| `awsConfig.etcdSnapshotEndpoint` | `string` |  | yes |
| `awsConfig.etcdSnapshotBucket` | `string` |  | yes |
| `awsConfig.eksRegion` | `string` |  | yes |
| `awsConfig.enablePrimaryIPv6` | `bool` | `false` |  |
| `awsConfig.httpProtocolIPv6` | `string` | `disabled` |  |
| `awsConfig.ipAddressType` | `string` | `ipv4` |  |
| `awsConfig.ipv6AddressCount` | `string` |  | yes |
| `awsConfig.ipv6AddressOnly` | `bool` | `false` |  |
| `awsConfig.ipFamily` | `string` | `ipv4` |  |
| `awsConfig.loadBalancerType` | `string` | `ipv4` |  |
| `awsConfig.networking` | `*Networking` |  | yes |
| `awsConfig.networking.stackPreference` | `string` |  | yes |
| `awsConfig.privateAccess` | `bool` |  | yes |
| `awsConfig.publicAccess` | `bool` |  | yes |
| `awsConfig.rancherSubnetID` | `string` |  | yes |
| `awsConfig.registryRootSize` | `int64` |  | yes |
| `awsConfig.region` | `string` |  | yes |
| `awsConfig.awsUser` | `string` |  | yes |
| `awsConfig.targetType` | `string` | `instance` |  |
| `awsConfig.timeout` | `string` |  | yes |
| `awsConfig.windows2019AMI` | `string` |  | yes |
| `awsConfig.windows2022AMI` | `string` |  | yes |
| `awsConfig.windows2025AMI` | `string` |  | yes |
| `awsConfig.windowsAWSUser` | `string` |  | yes |
| `awsConfig.windows2019Password` | `string` |  | yes |
| `awsConfig.windowsInstanceType` | `string` |  | yes |
| `awsConfig.windowsKeyName` | `string` |  | yes |
| `awsConfig.windowsVolumeType` | `string` |  | yes |
| `awsCredentials` | `aws.Credentials` |  | yes |
| `awsCredentials.awsAccessKey` | `string` |  | yes |
| `awsCredentials.awsSecretKey` | `string` |  | yes |
| `azureConfig` | `azure.Config` |  | yes |
| `azureConfig.aksNodeCount` | `string` |  | yes |
| `azureConfig.availabilitySet` | `string` |  | yes |
| `azureConfig.availabilityZones` | `[]string` |  | yes |
| `azureConfig.customData` | `string` |  | yes |
| `azureConfig.diskSize` | `string` |  | yes |
| `azureConfig.dns` | `string` |  | yes |
| `azureConfig.faultDomainCount` | `string` |  | yes |
| `azureConfig.image` | `string` |  | yes |
| `azureConfig.imageOffer` | `string` |  | yes |
| `azureConfig.imageVersion` | `string` |  | yes |
| `azureConfig.keyPath` | `string` |  | yes |
| `azureConfig.location` | `string` |  | yes |
| `azureConfig.managedDisks` | `bool` |  | yes |
| `azureConfig.mode` | `string` |  | yes |
| `azureConfig.name` | `string` |  | yes |
| `azureConfig.networkDNSServiceIp` | `string` |  | yes |
| `azureConfig.networkDockerBridgeCIDR` | `string` |  | yes |
| `azureConfig.networkPlugin` | `string` |  | yes |
| `azureConfig.networkServiceCIDR` | `string` |  | yes |
| `azureConfig.noPublicIp` | `bool` |  | yes |
| `azureConfig.nsg` | `string` |  | yes |
| `azureConfig.openPort` | `[]string` |  | yes |
| `azureConfig.outboundType` | `string` |  | yes |
| `azureConfig.osDiskSizeGB` | `int64` |  | yes |
| `azureConfig.privateIpAddress` | `string` |  | yes |
| `azureConfig.publisher` | `string` |  | yes |
| `azureConfig.resourceGroup` | `string` |  | yes |
| `azureConfig.resourceLocation` | `string` |  | yes |
| `azureConfig.sku` | `string` |  | yes |
| `azureConfig.size` | `string` |  | yes |
| `azureConfig.sshUser` | `string` |  | yes |
| `azureConfig.staticPublicIp` | `bool` |  | yes |
| `azureConfig.storageType` | `string` |  | yes |
| `azureConfig.subnet` | `string` |  | yes |
| `azureConfig.subnetPrefix` | `string` |  | yes |
| `azureConfig.taints` | `[]string` |  | yes |
| `azureConfig.updateDomainCount` | `string` |  | yes |
| `azureConfig.usePrivateIp` | `bool` |  | yes |
| `azureConfig.vmSize` | `string` |  | yes |
| `azureConfig.vnet` | `string` |  | yes |
| `azureCredentials` | `azure.Credentials` |  | yes |
| `azureCredentials.clientId` | `string` |  | yes |
| `azureCredentials.clientSecret` | `string` |  | yes |
| `azureCredentials.environment` | `string` |  | yes |
| `azureCredentials.subscriptionId` | `string` |  | yes |
| `azureCredentials.tenantId` | `string` |  | yes |
| `googleConfig` | `google.Config` |  | yes |
| `googleConfig.diskSize` | `int64` |  | yes |
| `googleConfig.diskType` | `string` |  | yes |
| `googleConfig.image` | `string` |  | yes |
| `googleConfig.keyPath` | `string` |  | yes |
| `googleConfig.imageType` | `string` |  | yes |
| `googleConfig.machineImage` | `string` |  | yes |
| `googleConfig.machineType` | `string` |  | yes |
| `googleConfig.network` | `string` |  | yes |
| `googleConfig.projectID` | `string` |  | yes |
| `googleConfig.size` | `int64` |  | yes |
| `googleConfig.sshUser` | `string` |  | yes |
| `googleConfig.subnetwork` | `string` |  | yes |
| `googleConfig.region` | `string` |  | yes |
| `googleConfig.zone` | `string` |  | yes |
| `googleCredentials` | `google.Credentials` |  | yes |
| `googleCredentials.authEncodedJson` | `string` |  | yes |
| `harvesterConfig` | `harvester.Config` |  | yes |
| `harvesterConfig.diskSize` | `string` |  | yes |
| `harvesterConfig.cpuCount` | `string` |  | yes |
| `harvesterConfig.memorySize` | `string` |  | yes |
| `harvesterConfig.networkNames` | `[]string` |  | yes |
| `harvesterConfig.imageName` | `string` |  | yes |
| `harvesterConfig.sshUser` | `string` |  | yes |
| `harvesterConfig.vmNamespace` | `string` |  | yes |
| `harvesterConfig.userData` | `string` |  | yes |
| `harvesterCredentials` | `harvester.Credentials` |  | yes |
| `harvesterCredentials.clusterID` | `string` |  | yes |
| `harvesterCredentials.clusterType` | `string` |  | yes |
| `harvesterCredentials.kubeconfigContent` | `string` |  | yes |
| `linodeConfig` | `linode.Config` |  | yes |
| `linodeConfig.clientConnThrottle` | `int64` |  | yes |
| `linodeConfig.domain` | `string` |  | yes |
| `linodeConfig.linodeImage` | `string` |  | yes |
| `linodeConfig.linodeRootPass` | `string` |  | yes |
| `linodeConfig.privateIP` | `bool` |  | yes |
| `linodeConfig.region` | `string` |  | yes |
| `linodeConfig.soaEmail` | `string` |  | yes |
| `linodeConfig.swapSize` | `int64` |  | yes |
| `linodeConfig.tags` | `[]string` |  | yes |
| `linodeConfig.timeout` | `string` |  | yes |
| `linodeConfig.type` | `string` |  | yes |
| `linodeCredentials` | `linode.Credentials` |  | yes |
| `linodeCredentials.linodeToken` | `string` |  | yes |
| `vsphereConfig` | `vsphere.Config` |  | yes |
| `vsphereConfig.boot2dockerURL` | `string` |  | yes |
| `vsphereConfig.cfgparam` | `[]string` |  | yes |
| `vsphereConfig.cloneFrom` | `string` |  | yes |
| `vsphereConfig.cloudConfig` | `string` |  | yes |
| `vsphereConfig.cloudinit` | `string` |  | yes |
| `vsphereConfig.contentLibrary` | `string` |  | yes |
| `vsphereConfig.cpuCount` | `string` |  | yes |
| `vsphereConfig.creationType` | `string` |  | yes |
| `vsphereConfig.customAttribute` | `[]string` |  | yes |
| `vsphereConfig.dataCenter` | `string` |  | yes |
| `vsphereConfig.dataStore` | `string` |  | yes |
| `vsphereConfig.datastoreCluster` | `string` |  | yes |
| `vsphereConfig.diskSize` | `string` |  | yes |
| `vsphereConfig.firmware` | `string` |  | yes |
| `vsphereConfig.folder` | `string` |  | yes |
| `vsphereConfig.guestID` | `string` |  | yes |
| `vsphereConfig.hostSystem` | `string` |  | yes |
| `vsphereConfig.memorySize` | `string` |  | yes |
| `vsphereConfig.network` | `[]string` |  | yes |
| `vsphereConfig.os` | `string` |  | yes |
| `vsphereConfig.pool` | `string` |  | yes |
| `vsphereConfig.sshPassword` | `string` |  | yes |
| `vsphereConfig.sshPort` | `string` |  | yes |
| `vsphereConfig.sshUser` | `string` |  | yes |
| `vsphereConfig.sshUserGroup` | `string` |  | yes |
| `vsphereConfig.standaloneNetwork` | `string` |  | yes |
| `vsphereConfig.tag` | `[]string` |  | yes |
| `vsphereConfig.vappIpallocationpolicy` | `string` |  | yes |
| `vsphereConfig.vappIpprotocol` | `string` |  | yes |
| `vsphereConfig.vappProperty` | `[]string` |  | yes |
| `vsphereConfig.vappTransport` | `string` |  | yes |
| `vsphereConfig.vsphereUser` | `string` |  | yes |
| `vsphereCredentials` | `vsphere.Credentials` |  | yes |
| `vsphereCredentials.password` | `string` |  | yes |
| `vsphereCredentials.username` | `string` |  | yes |
| `vsphereCredentials.vcenter` | `string` |  | yes |
| `vsphereCredentials.vcenterPort` | `string` |  | yes |
| `adConfig` | `authproviders.ADConfig` |  | yes |
| `adConfig.port` | `int64` |  | yes |
| `adConfig.servers` | `[]string` |  | yes |
| `adConfig.serviceAccountPassword` | `string` |  | yes |
| `adConfig.serviceAccountUsername` | `string` |  | yes |
| `adConfig.userSearchBase` | `string` |  | yes |
| `adConfig.testUsername` | `string` |  | yes |
| `adConfig.testPassword` | `string` |  | yes |
| `adConfig.groupSearchBase` | `string` |  | yes |
| `adConfig.enabled` | `*bool` |  | yes |
| `adConfig.tls` | `*bool` |  | yes |
| `adConfig.startTLS` | `*bool` |  | yes |
| `adConfig.nestedGroupMembershipEnabled` | `*bool` |  | yes |
| `azureADConfig` | `authproviders.AzureADConfig` |  | yes |
| `azureADConfig.applicationID` | `string` |  | yes |
| `azureADConfig.applicationSecret` | `string` |  | yes |
| `azureADConfig.authEndpoint` | `string` |  | yes |
| `azureADConfig.graphEndpoint` | `string` |  | yes |
| `azureADConfig.tenantID` | `string` |  | yes |
| `azureADConfig.tokenEndpoint` | `string` |  | yes |
| `githubConfig` | `authproviders.GithubConfig` |  | yes |
| `githubConfig.clientID` | `string` |  | yes |
| `githubConfig.clientSecret` | `string` |  | yes |
| `keycloakSAMLConfig` | `authproviders.KeycloakSAMLConfig` |  | yes |
| `keycloakSAMLConfig.displayNameField` | `string` |  | yes |
| `keycloakSAMLConfig.groupsField` | `string` |  | yes |
| `keycloakSAMLConfig.idpMetadataContent` | `string` |  | yes |
| `keycloakSAMLConfig.rancherApiHost` | `string` |  | yes |
| `keycloakSAMLConfig.entityID` | `string` |  | yes |
| `keycloakSAMLConfig.spCert` | `string` |  | yes |
| `keycloakSAMLConfig.spKey` | `string` |  | yes |
| `keycloakSAMLConfig.uidField` | `string` |  | yes |
| `keycloakSAMLConfig.userNameField` | `string` |  | yes |
| `keycloakSAMLConfig.accessMode` | `string` |  | yes |
| `keycloakSAMLConfig.allowedPrincipalIds` | `[]string` |  | yes |
| `keycloakSAMLConfig.enabled` | `*bool` |  | yes |
| `keycloakOIDCConfig` | `authproviders.KeycloakOIDCConfig` |  | yes |
| `keycloakOIDCConfig.clientId` | `string` |  | yes |
| `keycloakOIDCConfig.clientSecret` | `string` |  | yes |
| `keycloakOIDCConfig.issuer` | `string` |  | yes |
| `keycloakOIDCConfig.rancherUrl` | `string` |  | yes |
| `keycloakOIDCConfig.authEndpoint` | `string` |  | yes |
| `keycloakOIDCConfig.tokenEndpoint` | `string` |  | yes |
| `keycloakOIDCConfig.userInfoEndpoint` | `string` |  | yes |
| `keycloakOIDCConfig.jwksUrl` | `string` |  | yes |
| `keycloakOIDCConfig.endSessionEndpoint` | `string` |  | yes |
| `keycloakOIDCConfig.scopes` | `string` |  | yes |
| `keycloakOIDCConfig.groupsField` | `string` |  | yes |
| `keycloakOIDCConfig.groupSearchEnabled` | `*bool` |  | yes |
| `keycloakOIDCConfig.certificate` | `string` |  | yes |
| `keycloakOIDCConfig.privateKey` | `string` |  | yes |
| `keycloakOIDCConfig.accessMode` | `string` |  | yes |
| `keycloakOIDCConfig.allowedPrincipalIds` | `[]string` |  | yes |
| `keycloakOIDCConfig.enabled` | `*bool` |  | yes |
| `oktaConfig` | `authproviders.OktaConfig` |  | yes |
| `oktaConfig.displayNameField` | `string` |  | yes |
| `oktaConfig.groupsField` | `string` |  | yes |
| `oktaConfig.idpMetadataContent` | `string` |  | yes |
| `oktaConfig.spCert` | `string` |  | yes |
| `oktaConfig.spKey` | `string` |  | yes |
| `oktaConfig.uidField` | `string` |  | yes |
| `oktaConfig.userNameField` | `string` |  | yes |
| `openLDAPConfig` | `authproviders.OpenLDAPConfig` |  | yes |
| `openLDAPConfig.port` | `int64` |  | yes |
| `openLDAPConfig.servers` | `[]string` |  | yes |
| `openLDAPConfig.serviceAccountDistinguishedName` | `string` |  | yes |
| `openLDAPConfig.serviceAccountPassword` | `string` |  | yes |
| `openLDAPConfig.userSearchBase` | `string` |  | yes |
| `openLDAPConfig.testUsername` | `string` |  | yes |
| `openLDAPConfig.testPassword` | `string` |  | yes |
| `openLDAPConfig.groupSearchBase` | `string` |  | yes |
| `openLDAPConfig.enabled` | `*bool` |  | yes |
| `openLDAPConfig.tls` | `*bool` |  | yes |
| `openLDAPConfig.nestedGroupMembershipEnabled` | `*bool` |  | yes |
| `airgapBastion` | `string` |  | yes |
| `authProvider` | `string` |  | yes |
| `resourcePrefix` | `string` |  | yes |
| `cni` | `string` |  | yes |
| `chartValues` | `string` |  | yes |
| `dataDirectories` | `*DataDirectories` |  | yes |
| `dataDirectories.systemAgentPath` | `string` |  | yes |
| `dataDirectories.provisioningPath` | `string` |  | yes |
| `dataDirectories.k8sDistroPath` | `string` |  | yes |
| `disable-kube-proxy` | `string` |  | yes |
| `defaultClusterRoleForProjectMembers` | `string` |  | yes |
| `downstreamClusterProvider` | `string` |  | yes |
| `enableNetworkPolicy` | `bool` |  | yes |
| `etcd` | `*rkev1.ETCD` |  | yes |
| `generateV3Token` | `bool` | `false` |  |
| `localAuthEndpoint` | `bool` | `false` |  |
| `localCluster` | `string` | `rke2` |  |
| `localHostedCluster` | `bool` |  | yes |
| `armArchitecture` | `bool` | `false` |  |
| `mixedArchitecture` | `bool` | `false` |  |
| `module` | `string` |  | yes |
| `networkPlugin` | `string` |  | yes |
| `partnerRC` | `bool` | `false` |  |
| `privateFullChainPath` | `string` |  | yes |
| `privateCertKeyPath` | `string` |  | yes |
| `privateKeyPath` | `string` |  | yes |
| `privateRegistries` | `*PrivateRegistries` |  | yes |
| `privateRegistries.authConfigSecretName` | `string` |  | yes |
| `privateRegistries.caBundle` | `string` |  | yes |
| `privateRegistries.engineInsecureRegistry` | `string` |  | yes |
| `privateRegistries.insecure` | `bool` |  | yes |
| `privateRegistries.mirrorEndpoint` | `string` |  | yes |
| `privateRegistries.mirrorHostname` | `string` |  | yes |
| `privateRegistries.mirrorRewrite` | `string` |  | yes |
| `privateRegistries.password` | `string` |  | yes |
| `privateRegistries.systemDefaultRegistry` | `string` |  | yes |
| `privateRegistries.tlsSecretName` | `string` |  | yes |
| `privateRegistries.url` | `string` |  | yes |
| `privateRegistries.username` | `string` |  | yes |
| `proxy` | `*Proxy` |  | yes |
| `proxy.proxyBastion` | `string` |  | yes |
| `provider` | `string` |  | yes |
| `providerVersion` | `string` |  | yes |
| `providerVersions` | `map[string]string` |  | yes |
| `standalone` | `*Standalone` |  | yes |
| `standalone.bootstrapPassword` | `string` |  | yes |
| `standalone.certManagerVersion` | `string` |  | yes |
| `standalone.chartVersion` | `string` |  | yes |
| `standalone.featureFlags` | `*FeatureFlags` |  | yes |
| `standalone.featureFlags.mcm` | `string` |  | yes |
| `standalone.featureFlags.upgradedMCM` | `string` |  | yes |
| `standalone.k3sVersion` | `string` |  | yes |
| `standalone.rancherAgentImage` | `string` |  | yes |
| `standalone.rancherChartRepository` | `string` |  | yes |
| `standalone.rancherHostname` | `string` |  | yes |
| `standalone.rancherImage` | `string` |  | yes |
| `standalone.rancherTagVersion` | `string` |  | yes |
| `standalone.registryUsername` | `string` |  | yes |
| `standalone.registryPassword` | `string` |  | yes |
| `standalone.repo` | `string` |  | yes |
| `standalone.osUser` | `string` |  | yes |
| `standalone.osGroup` | `string` |  | yes |
| `standalone.rke2Version` | `string` |  | yes |
| `standalone.s3Enabled` | `bool` | `false` |  |
| `standalone.upgradeAirgapRancher` | `bool` |  | yes |
| `standalone.upgradeDualStackRancher` | `bool` |  | yes |
| `standalone.upgradeIPv6Rancher` | `bool` |  | yes |
| `standalone.upgradeLocalCluster` | `bool` |  | yes |
| `standalone.upgradeProxyRancher` | `bool` |  | yes |
| `standalone.upgradeRancher` | `bool` |  | yes |
| `standalone.upgradedRancherChartRepository` | `string` |  | yes |
| `standalone.upgradedRancherChartVersion` | `string` |  | yes |
| `standalone.upgradedRancherImage` | `string` |  | yes |
| `standalone.upgradedRancherAgentImage` | `string` |  | yes |
| `standalone.upgradedRancherRepo` | `string` |  | yes |
| `standalone.upgradedRancherTagVersion` | `string` |  | yes |
| `standaloneRegistry` | `*StandaloneRegistry` |  | yes |
| `standaloneRegistry.assetsPath` | `string` |  | yes |
| `standaloneRegistry.authenticated` | `bool` |  | yes |
| `standaloneRegistry.authRegistryFQDN` | `string` |  | yes |
| `standaloneRegistry.createAuthGlobalRegistry` | `bool` | `false` |  |
| `standaloneRegistry.createUnauthGlobalRegistry` | `bool` | `false` |  |
| `standaloneRegistry.ecrFQDN` | `string` |  | yes |
| `standaloneRegistry.ecrURI` | `string` |  | yes |
| `standaloneRegistry.ecrUsername` | `string` |  | yes |
| `standaloneRegistry.ecrPassword` | `string` |  | yes |
| `standaloneRegistry.enabled` | `bool` | `false` |  |
| `standaloneRegistry.globalRegistryFQDN` | `string` |  | yes |
| `standaloneRegistry.unauthRegistryFQDN` | `string` |  | yes |
| `standaloneRegistry.registryName` | `string` |  | yes |
| `standaloneRegistry.registryPath` | `string` |  | yes |
| `standaloneRegistry.registryPassword` | `string` |  | yes |
| `standaloneRegistry.registryUsername` | `string` |  | yes |
| `standaloneRegistry.upgradedAssetsPath` | `string` |  | yes |
| `standaloneRegistry.useAuthGlobalRegistry` | `bool` | `true` |  |
| `timeSleep` | `string` |  | yes |
| `windowsPrivateKeyPath` | `string` |  | yes |
| `rancherConfig` | `*RancherConfig` |  | yes |
| `rancherConfig.awsConfig` | `aws.Config` |  | yes |
| `rancherConfig.awsConfig.ami` | `string` |  | yes |
| `rancherConfig.awsConfig.awsInstanceType` | `string` |  | yes |
| `rancherConfig.awsConfig.armAMI` | `string` |  | yes |
| `rancherConfig.awsConfig.armInstanceType` | `string` |  | yes |
| `rancherConfig.awsConfig.awsKeyName` | `string` |  | yes |
| `rancherConfig.awsConfig.awsVolumeType` | `string` |  | yes |
| `rancherConfig.awsConfig.awsRootSize` | `int64` |  | yes |
| `rancherConfig.awsConfig.awsSecurityGroupNames` | `[]string` |  | yes |
| `rancherConfig.awsConfig.awsSecurityGroups` | `[]string` |  | yes |
| `rancherConfig.awsConfig.awsSubnetID` | `string` |  | yes |
| `rancherConfig.awsConfig.awsSubnets` | `[]string` |  | yes |
| `rancherConfig.awsConfig.awsVpcID` | `string` |  | yes |
| `rancherConfig.awsConfig.awsVpcIP` | `string` |  | yes |
| `rancherConfig.awsConfig.awsRoute53Zone` | `string` |  | yes |
| `rancherConfig.awsConfig.awsZoneLetter` | `string` |  | yes |
| `rancherConfig.awsConfig.clusterCIDR` | `string` |  | yes |
| `rancherConfig.awsConfig.serviceCIDR` | `string` |  | yes |
| `rancherConfig.awsConfig.etcdSnapshotEndpoint` | `string` |  | yes |
| `rancherConfig.awsConfig.etcdSnapshotBucket` | `string` |  | yes |
| `rancherConfig.awsConfig.eksRegion` | `string` |  | yes |
| `rancherConfig.awsConfig.enablePrimaryIPv6` | `bool` | `false` |  |
| `rancherConfig.awsConfig.httpProtocolIPv6` | `string` | `disabled` |  |
| `rancherConfig.awsConfig.ipAddressType` | `string` | `ipv4` |  |
| `rancherConfig.awsConfig.ipv6AddressCount` | `string` |  | yes |
| `rancherConfig.awsConfig.ipv6AddressOnly` | `bool` | `false` |  |
| `rancherConfig.awsConfig.ipFamily` | `string` | `ipv4` |  |
| `rancherConfig.awsConfig.loadBalancerType` | `string` | `ipv4` |  |
| `rancherConfig.awsConfig.networking` | `*Networking` |  | yes |
| `rancherConfig.awsConfig.privateAccess` | `bool` |  | yes |
| `rancherConfig.awsConfig.publicAccess` | `bool` |  | yes |
| `rancherConfig.awsConfig.rancherSubnetID` | `string` |  | yes |
| `rancherConfig.awsConfig.registryRootSize` | `int64` |  | yes |
| `rancherConfig.awsConfig.region` | `string` |  | yes |
| `rancherConfig.awsConfig.awsUser` | `string` |  | yes |
| `rancherConfig.awsConfig.targetType` | `string` | `instance` |  |
| `rancherConfig.awsConfig.timeout` | `string` |  | yes |
| `rancherConfig.awsConfig.windows2019AMI` | `string` |  | yes |
| `rancherConfig.awsConfig.windows2022AMI` | `string` |  | yes |
| `rancherConfig.awsConfig.windows2025AMI` | `string` |  | yes |
| `rancherConfig.awsConfig.windowsAWSUser` | `string` |  | yes |
| `rancherConfig.awsConfig.windows2019Password` | `string` |  | yes |
| `rancherConfig.awsConfig.windowsInstanceType` | `string` |  | yes |
| `rancherConfig.awsConfig.windowsKeyName` | `string` |  | yes |
| `rancherConfig.awsConfig.windowsVolumeType` | `string` |  | yes |

## `sshPath`

Go type: `shepherd/pkg/nodes.SSHPath` · loaded by test packages: 56 (e.g. `validation/auth/kubeconfigs`, `validation/certificates`, `validation/certificates/capipnp/k3s`, `validation/certificates/capipnp/rke2`)

Required by defaults files: `sshPath.sshPath`

| Field | Type | Default | omitempty |
|---|---|---|---|
| `sshPath` | `string` |  |  |

## `capipnp`

Go type: `actions/capipnp.Config` · loaded by test packages: 55 (e.g. `validation/auth/kubeconfigs`, `validation/certificates`, `validation/certificates/capipnp/k3s`, `validation/certificates/capipnp/rke2`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `awsTemplate` | `providers.AWSTemplate` |  | yes |
| `awsTemplate.ami` | `string` |  | yes |
| `awsTemplate.controlPlaneSecurityGroup` | `string` |  | yes |
| `awsTemplate.nodeSecurityGroup` | `string` |  | yes |
| `awsTemplate.region` | `string` |  | yes |
| `awsTemplate.sshKeyName` | `string` |  | yes |
| `awsTemplate.subnetId` | `string` |  | yes |
| `awsTemplate.vpcId` | `string` |  | yes |
| `awsCredentials` | `providers.AWSCredentials` |  | yes |
| `awsCredentials.accessKeyID` | `string` |  | yes |
| `awsCredentials.secretAccessKey` | `string` |  | yes |
| `vsphereTemplate` | `providers.VSphereTemplate` |  | yes |
| `vsphereTemplate.datacenter` | `string` |  | yes |
| `vsphereTemplate.datastore` | `string` |  | yes |
| `vsphereTemplate.diskGiB` | `int` |  | yes |
| `vsphereTemplate.folder` | `string` |  | yes |
| `vsphereTemplate.host` | `string` |  | yes |
| `vsphereTemplate.memoryMiB` | `int` |  | yes |
| `vsphereTemplate.networkName` | `string` |  | yes |
| `vsphereTemplate.numCPUs` | `int` |  | yes |
| `vsphereTemplate.resourcePool` | `string` |  | yes |
| `vsphereTemplate.template` | `string` |  | yes |
| `vsphereCredentials` | `providers.VSphereCredentials` |  | yes |
| `vsphereCredentials.username` | `string` |  | yes |
| `vsphereCredentials.password` | `string` |  | yes |
| `credYAML` | `string` |  | yes |
| `clusterNamePrefix` | `string` |  | yes |
| `kubernetesVersion` | `string` |  | yes |
| `clusterYAML` | `string` |  | yes |
| `clusterStaticIdentityYAML` | `string` |  | yes |
| `provider` | `string` |  | yes |
| `providerYAML` | `string` |  | yes |

## `clusterConfig`

Go type: `actions/clusters.ClusterConfig` · loaded by test packages: 55 (e.g. `validation/auth/kubeconfigs`, `validation/certificates`, `validation/certificates/capipnp/k3s`, `validation/certificates/capipnp/rke2`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `kubernetesVersion` | `string` |  |  |
| `cni` | `string` |  |  |
| `psact` | `string` |  |  |
| `pni` | `bool` |  |  |
| `machinepools` | `[]provisioningInput.MachinePools` |  |  |
| `machinepools.machinePoolConfig` | `machinepools.MachinePoolConfig` | `[]` |  |
| `machinepools.machinePoolConfig.name` | `string` |  | yes |
| `machinepools.machinePoolConfig.drainBeforeDelete` | `bool` |  | yes |
| `machinepools.machinePoolConfig.hostnameLengthLimit` | `int` | `0` |  |
| `machinepools.machinePoolConfig.nodeStartupTimeout` | `*metav1.Duration` |  | yes |
| `machinepools.machinePoolConfig.unhealthyNodeTimeout` | `*metav1.Duration` |  | yes |
| `machinepools.machinePoolConfig.maxUnhealthy` | `*string` |  | yes |
| `machinepools.machinePoolConfig.unhealthyRange` | `*string` |  | yes |
| `machinepools.machinePoolConfig.autoscalingMinSize` | `*int32` |  | yes |
| `machinepools.machinePoolConfig.autoscalingMaxSize` | `*int32` |  | yes |
| `machinepools.isSecure` | `bool` | `false` |  |
| `cloudProvider` | `string` |  |  |
| `enableNetworkPolicy` | `bool` | `false` |  |
| `providers` | `*[]string` |  |  |
| `provider` | `string` |  |  |
| `nodeProviders` | `*[]string` |  |  |
| `nodeProvider` | `string` |  |  |
| `hardened` | `bool` |  |  |
| `compliance` | `bool` |  |  |
| `addonConfig` | `*provisioningInput.AddOnConfig` |  |  |
| `addonConfig.chartValues` | `*rkev1.GenericMap` |  | yes |
| `addonConfig.additionalManifest` | `string` |  | yes |
| `agentEnvVars` | `[]rkev1.EnvVar` |  |  |
| `clusterAgent` | `*management.AgentDeploymentCustomization` |  |  |
| `clusterAgent.appendTolerations` | `[]Toleration` |  | yes |
| `clusterAgent.appendTolerations.effect` | `string` |  | yes |
| `clusterAgent.appendTolerations.key` | `string` |  | yes |
| `clusterAgent.appendTolerations.operator` | `string` |  | yes |
| `clusterAgent.appendTolerations.tolerationSeconds` | `*int64` |  | yes |
| `clusterAgent.appendTolerations.value` | `string` |  | yes |
| `clusterAgent.overrideAffinity` | `*Affinity` |  | yes |
| `clusterAgent.overrideAffinity.nodeAffinity` | `*NodeAffinity` |  | yes |
| `clusterAgent.overrideAffinity.podAffinity` | `*PodAffinity` |  | yes |
| `clusterAgent.overrideAffinity.podAntiAffinity` | `*PodAntiAffinity` |  | yes |
| `clusterAgent.overrideResourceRequirements` | `*ResourceRequirements` |  | yes |
| `clusterAgent.overrideResourceRequirements.claims` | `[]ResourceClaim` |  | yes |
| `clusterAgent.overrideResourceRequirements.limits` | `map[string]string` |  | yes |
| `clusterAgent.overrideResourceRequirements.requests` | `map[string]string` |  | yes |
| `clusterAgent.schedulingCustomization` | `*AgentSchedulingCustomization` |  | yes |
| `clusterAgent.schedulingCustomization.podDisruptionBudget` | `*PodDisruptionBudgetSpec` |  | yes |
| `clusterAgent.schedulingCustomization.priorityClass` | `*PriorityClassSpec` |  | yes |
| `fleetAgent` | `*management.AgentDeploymentCustomization` |  |  |
| `fleetAgent.appendTolerations` | `[]Toleration` |  | yes |
| `fleetAgent.appendTolerations.effect` | `string` |  | yes |
| `fleetAgent.appendTolerations.key` | `string` |  | yes |
| `fleetAgent.appendTolerations.operator` | `string` |  | yes |
| `fleetAgent.appendTolerations.tolerationSeconds` | `*int64` |  | yes |
| `fleetAgent.appendTolerations.value` | `string` |  | yes |
| `fleetAgent.overrideAffinity` | `*Affinity` |  | yes |
| `fleetAgent.overrideAffinity.nodeAffinity` | `*NodeAffinity` |  | yes |
| `fleetAgent.overrideAffinity.podAffinity` | `*PodAffinity` |  | yes |
| `fleetAgent.overrideAffinity.podAntiAffinity` | `*PodAntiAffinity` |  | yes |
| `fleetAgent.overrideResourceRequirements` | `*ResourceRequirements` |  | yes |
| `fleetAgent.overrideResourceRequirements.claims` | `[]ResourceClaim` |  | yes |
| `fleetAgent.overrideResourceRequirements.limits` | `map[string]string` |  | yes |
| `fleetAgent.overrideResourceRequirements.requests` | `map[string]string` |  | yes |
| `fleetAgent.schedulingCustomization` | `*AgentSchedulingCustomization` |  | yes |
| `fleetAgent.schedulingCustomization.podDisruptionBudget` | `*PodDisruptionBudgetSpec` |  | yes |
| `fleetAgent.schedulingCustomization.priorityClass` | `*PriorityClassSpec` |  | yes |
| `etcd` | `*rkev1.ETCD` |  |  |
| `labelsAndAnnotations` | `*provisioningInput.LabelsAndAnnotations` |  |  |
| `labelsAndAnnotations.labels` | `map[string]string` |  | yes |
| `labelsAndAnnotations.annotations` | `map[string]string` |  | yes |
| `networking` | `*provisioningInput.Networking` |  |  |
| `networking.clusterCIDR` | `string` |  | yes |
| `networking.clusterDNS` | `string` |  | yes |
| `networking.clusterDomain` | `string` |  | yes |
| `networking.serviceCIDR` | `string` |  | yes |
| `networking.nodePortServicePortRange` | `string` |  | yes |
| `networking.tlsSan` | `[]string` |  | yes |
| `networking.localClusterAuthEndpoint` | `*rkev1.LocalClusterAuthEndpoint` |  | yes |
| `networking.stackPreference` | `string` |  | yes |
| `registries` | `*provisioningInput.Registries` |  |  |
| `registries.rke2Registries` | `*rkev1.Registry` |  | yes |
| `registries.rke2Password` | `string` |  | yes |
| `registries.rke2Username` | `string` |  | yes |
| `upgradeStrategy` | `*rkev1.ClusterUpgradeStrategy` |  |  |
| `advanced` | `*provisioningInput.Advanced` |  |  |
| `advanced.machineSelectors` | `*[]rkev1.RKESystemConfig` |  | yes |
| `advanced.machineGlobalConfig` | `*rkev1.GenericMap` |  | yes |
| `advanced.kubeControllerManagerArgs` | `[]string` |  | yes |
| `advanced.kubeSchedulerArgs` | `[]string` |  | yes |
| `advanced.kubeAPIServerArgs` | `[]string` |  | yes |
| `advanced.dataDirectories` | `*rkev1.DataDirectories` |  | yes |
| `clusterSSHTests` | `[]provisioningInput.SSHTestCase` |  |  |
| `criDockerd` | `bool` |  |  |
| `pathToRepo` | `string` |  |  |
| `ipv6Cluster` | `bool` | `false` |  |
| `resourcePrefix` | `string` | `""` |  |
| `bastionUser` | `string` | `""` |  |
| `bastionWindowsUser` | `string` | `""` |  |
| `mixedArchitecture` | `bool` | `false` |  |

## `externalNodes`

Go type: `shepherd/pkg/nodes.ExternalNodeConfig` · loaded by test packages: 55 (e.g. `validation/auth/kubeconfigs`, `validation/certificates`, `validation/certificates/capipnp/k3s`, `validation/certificates/capipnp/rke2`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `nodes` | `map[int][]*Node` |  |  |

## `awsCredentials`

Go type: `shepherd/extensions/cloudcredentials.AmazonEC2CredentialConfig` · loaded by test packages: 51 (e.g. `validation/auth/kubeconfigs`, `validation/auth/metaproxy`, `validation/certificates`, `validation/certificates/capipnp/k3s`)

Required by defaults files: `awsCredentials.accessKey`, `awsCredentials.defaultRegion`, `awsCredentials.secretKey`

| Field | Type | Default | omitempty |
|---|---|---|---|
| `accessKey` | `string` |  |  |
| `secretKey` | `string` |  |  |
| `defaultRegion` | `string` |  | yes |

## `awsCredentials`

Go type: `validation/snapshot.awsCredentialsConfig` · loaded by test packages: 51 (e.g. `validation/auth/kubeconfigs`, `validation/auth/metaproxy`, `validation/certificates`, `validation/certificates/capipnp/k3s`)

Required by defaults files: `awsCredentials.accessKey`, `awsCredentials.defaultRegion`, `awsCredentials.secretKey`

| Field | Type | Default | omitempty |
|---|---|---|---|
| `secretKey` | `string` |  |  |
| `accessKey` | `string` |  |  |
| `defaultRegion` | `string` |  |  |

## `logging`

Go type: `actions/logging.Logging` · loaded by test packages: 45 (e.g. `validation/certificates`, `validation/certificates/capipnp/k3s`, `validation/certificates/capipnp/rke2`, `validation/certificates/k3s`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `level` | `*string` |  | yes |

## `awsEC2Configs`

Go type: `shepherd/clients/ec2.AWSEC2Configs` · loaded by test packages: 15 (e.g. `validation/charts/backup_restore`, `validation/fleet/provisioning`, `validation/fleet/provisioning/airgap`, `validation/provisioning/airgap`)

Required by defaults files: `awsEC2Configs.awsAccessKeyID`, `awsEC2Configs.awsEC2Config.awsAMI`, `awsEC2Configs.awsEC2Config.awsCICDInstanceTag`, `awsEC2Configs.awsEC2Config.awsSSHKeyName`, `awsEC2Configs.awsEC2Config.awsSecurityGroups`, `awsEC2Configs.awsEC2Config.awsUser`, `awsEC2Configs.awsSecretAccessKey`

| Field | Type | Default | omitempty |
|---|---|---|---|
| `awsEC2Config` | `[]AWSEC2Config` |  |  |
| `awsEC2Config.instanceType` | `string` |  |  |
| `awsEC2Config.awsRegionAZ` | `string` |  |  |
| `awsEC2Config.awsAMI` | `string` |  |  |
| `awsEC2Config.awsSecurityGroups` | `[]string` |  |  |
| `awsEC2Config.awsSubnetID` | `string` |  |  |
| `awsEC2Config.awsSSHKeyName` | `string` |  |  |
| `awsEC2Config.awsCICDInstanceTag` | `string` |  |  |
| `awsEC2Config.awsIAMProfile` | `string` |  |  |
| `awsEC2Config.awsUser` | `string` |  |  |
| `awsEC2Config.volumeSize` | `int` |  |  |
| `awsEC2Config.roles` | `[]string` |  |  |
| `awsAccessKeyID` | `string` |  |  |
| `awsSecretAccessKey` | `string` |  |  |
| `region` | `string` |  |  |

## `terratest`

Go type: `tfp-automation/config.TerratestConfig` · loaded by test packages: 15 (e.g. `validation/auth/provider/activedirectory`, `validation/auth/provider/keycloakoidc`, `validation/auth/provider/keycloaksaml`, `validation/auth/provider/openldap`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `aksKubernetesVersion` | `string` |  | yes |
| `eksKubernetesVersion` | `string` |  | yes |
| `gkeKubernetesVersion` | `string` |  | yes |
| `kubernetesVersion` | `string` |  | yes |
| `localQaseReporting` | `bool` | `false` |  |
| `nodepools` | `[]Nodepool` |  | yes |
| `nodepools.quantity` | `int64` |  | yes |
| `nodepools.etcd` | `bool` |  | yes |
| `nodepools.controlplane` | `bool` |  | yes |
| `nodepools.windows` | `bool` |  | yes |
| `nodepools.diskSize` | `int64` |  | yes |
| `nodepools.worker` | `bool` |  | yes |
| `nodepools.instanceType` | `string` |  | yes |
| `nodepools.desiredSize` | `int64` |  | yes |
| `nodepools.maxSize` | `int64` |  | yes |
| `nodepools.minSize` | `int64` |  | yes |
| `nodepools.maxPodsConstraint` | `int64` |  | yes |
| `pathToRepo` | `string` |  | yes |
| `psact` | `string` |  | yes |
| `snapshotInput` | `Snapshots` |  | yes |
| `snapshotInput.createSnapshot` | `bool` |  | yes |
| `snapshotInput.restoreSnapshot` | `bool` |  | yes |
| `snapshotInput.snapshotName` | `string` |  | yes |
| `snapshotInput.snapshotRestore` | `string` |  | yes |
| `standaloneLogging` | `bool` |  | yes |
| `tfLogging` | `bool` |  | yes |

## `awsMachineConfigs`

Go type: `actions/machinepools.AWSMachineConfigs` · loaded by test packages: 14 (e.g. `validation/auth/kubeconfigs`, `validation/deleting/capipnp/k3s`, `validation/deleting/capipnp/rke2`, `validation/deleting/k3s`)

Required by defaults files: `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.instanceType`, `awsMachineConfigs.awsMachineConfig.rootSize`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType`, `awsMachineConfigs.awsMachineConfig.vpcId`

| Field | Type | Default | omitempty |
|---|---|---|---|
| `awsMachineConfig` | `[]AWSMachineConfig` |  |  |
| `awsMachineConfig.ami` | `string` |  |  |
| `awsMachineConfig.enablePrimaryIpv6` | `bool` |  |  |
| `awsMachineConfig.httpProtocolIpv6` | `string` |  |  |
| `awsMachineConfig.iamInstanceProfile` | `string` |  |  |
| `awsMachineConfig.instanceType` | `string` |  |  |
| `awsMachineConfig.ipv6AddressCount` | `string` |  |  |
| `awsMachineConfig.ipv6AddressOnly` | `bool` |  |  |
| `awsMachineConfig.privateAddressOnly` | `bool` |  |  |
| `awsMachineConfig.retries` | `string` |  |  |
| `awsMachineConfig.rootSize` | `string` |  |  |
| `awsMachineConfig.securityGroup` | `[]string` |  |  |
| `awsMachineConfig.sshUser` | `string` |  |  |
| `awsMachineConfig.subnetId` | `string` |  |  |
| `awsMachineConfig.usePrivateAddress` | `bool` |  |  |
| `awsMachineConfig.vpcId` | `string` |  |  |
| `awsMachineConfig.volumeType` | `string` |  |  |
| `awsMachineConfig.zone` | `string` |  |  |
| `region` | `string` |  |  |

## `azureMachineConfigs`

Go type: `actions/machinepools.AzureMachineConfigs` · loaded by test packages: 14 (e.g. `validation/auth/kubeconfigs`, `validation/deleting/capipnp/k3s`, `validation/deleting/capipnp/rke2`, `validation/deleting/k3s`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `azureMachineConfig` | `[]AzureMachineConfig` |  |  |
| `azureMachineConfig.availabilitySet` | `string` |  |  |
| `azureMachineConfig.diskSize` | `string` |  |  |
| `azureMachineConfig.dns` | `string` |  | yes |
| `azureMachineConfig.faultDomainCount` | `string` |  |  |
| `azureMachineConfig.location` | `string` |  |  |
| `azureMachineConfig.image` | `string` |  |  |
| `azureMachineConfig.managedDisks` | `bool` |  |  |
| `azureMachineConfig.noPublicIp` | `bool` |  |  |
| `azureMachineConfig.nsg` | `string` |  |  |
| `azureMachineConfig.openPort` | `[]string` |  |  |
| `azureMachineConfig.privateIpAddress` | `string` |  | yes |
| `azureMachineConfig.resourceGroup` | `string` |  |  |
| `azureMachineConfig.size` | `string` |  |  |
| `azureMachineConfig.sshUser` | `string` |  |  |
| `azureMachineConfig.staticPublicIp` | `bool` |  |  |
| `azureMachineConfig.storageType` | `string` |  |  |
| `azureMachineConfig.subnet` | `string` |  |  |
| `azureMachineConfig.subnetPrefix` | `string` |  |  |
| `azureMachineConfig.updateDomainCount` | `string` |  |  |
| `azureMachineConfig.usePrivateIp` | `bool` |  |  |
| `azureMachineConfig.vnet` | `string` |  |  |
| `environment` | `string` |  |  |

## `doMachineConfigs`

Go type: `actions/machinepools.DOMachineConfigs` · loaded by test packages: 14 (e.g. `validation/auth/kubeconfigs`, `validation/deleting/capipnp/k3s`, `validation/deleting/capipnp/rke2`, `validation/deleting/k3s`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `doMachineConfig` | `[]DOMachineConfig` |  |  |
| `doMachineConfig.image` | `string` |  |  |
| `doMachineConfig.backups` | `bool` |  |  |
| `doMachineConfig.ipv6` | `bool` |  |  |
| `doMachineConfig.monitoring` | `bool` |  |  |
| `doMachineConfig.privateNetworking` | `bool` |  |  |
| `doMachineConfig.size` | `string` |  |  |
| `doMachineConfig.sshKeyContents` | `string` |  |  |
| `doMachineConfig.sshKeyFingerprint` | `string` |  |  |
| `doMachineConfig.sshPort` | `string` |  |  |
| `doMachineConfig.sshUser` | `string` |  |  |
| `doMachineConfig.tags` | `string` |  |  |
| `doMachineConfig.userdata` | `string` |  |  |
| `region` | `string` |  |  |

## `harvesterMachineConfigs`

Go type: `actions/machinepools.HarvesterMachineConfigs` · loaded by test packages: 14 (e.g. `validation/auth/kubeconfigs`, `validation/deleting/capipnp/k3s`, `validation/deleting/capipnp/rke2`, `validation/deleting/k3s`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `harvesterMachineConfig` | `[]HarvesterMachineConfig` |  |  |
| `harvesterMachineConfig.diskSize` | `string` |  |  |
| `harvesterMachineConfig.cpuCount` | `string` |  |  |
| `harvesterMachineConfig.memorySize` | `string` |  |  |
| `harvesterMachineConfig.networkName` | `string` |  |  |
| `harvesterMachineConfig.imageName` | `string` |  |  |
| `harvesterMachineConfig.diskBus` | `string` |  |  |
| `harvesterMachineConfig.sshUser` | `string` |  |  |
| `harvesterMachineConfig.userData` | `string` |  |  |
| `vmNamespace` | `string` |  |  |

## `linodeMachineConfigs`

Go type: `actions/machinepools.LinodeMachineConfigs` · loaded by test packages: 14 (e.g. `validation/auth/kubeconfigs`, `validation/deleting/capipnp/k3s`, `validation/deleting/capipnp/rke2`, `validation/deleting/k3s`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `linodeMachineConfig` | `[]LinodeMachineConfig` |  |  |
| `linodeMachineConfig.authorizedUsers` | `string` |  |  |
| `linodeMachineConfig.dockerPort` | `string` |  |  |
| `linodeMachineConfig.createPrivateIp` | `bool` |  |  |
| `linodeMachineConfig.image` | `string` |  |  |
| `linodeMachineConfig.instanceType` | `string` |  |  |
| `linodeMachineConfig.rootPass` | `string` |  |  |
| `linodeMachineConfig.sshPort` | `string` |  |  |
| `linodeMachineConfig.sshUser` | `string` |  |  |
| `linodeMachineConfig.stackscript` | `string` |  |  |
| `linodeMachineConfig.stackscriptData` | `string` |  |  |
| `linodeMachineConfig.swapSize` | `string` |  |  |
| `linodeMachineConfig.tags` | `string` |  |  |
| `linodeMachineConfig.uaPrefix` | `string` |  |  |
| `region` | `string` |  |  |

## `vmwarevsphereMachineConfigs`

Go type: `actions/machinepools.VmwarevsphereMachineConfigs` · loaded by test packages: 14 (e.g. `validation/auth/kubeconfigs`, `validation/deleting/capipnp/k3s`, `validation/deleting/capipnp/rke2`, `validation/deleting/k3s`)

Required by defaults files: `vmwarevsphereMachineConfigs.vmwarevsphereMachineConfig.cloneFrom`, `vmwarevsphereMachineConfigs.vmwarevsphereMachineConfig.cpuCount`, `vmwarevsphereMachineConfigs.vmwarevsphereMachineConfig.diskSize`, `vmwarevsphereMachineConfigs.vmwarevsphereMachineConfig.memorySize`, `vmwarevsphereMachineConfigs.vmwarevsphereMachineConfig.sshPassword`, `vmwarevsphereMachineConfigs.vmwarevsphereMachineConfig.sshUser`

| Field | Type | Default | omitempty |
|---|---|---|---|
| `vmwarevsphereMachineConfig` | `[]VmwarevsphereMachineConfig` |  |  |
| `vmwarevsphereMachineConfig.boot2dockerURL` | `string` |  |  |
| `vmwarevsphereMachineConfig.cfgparam` | `[]string` |  |  |
| `vmwarevsphereMachineConfig.cloneFrom` | `string` |  |  |
| `vmwarevsphereMachineConfig.cloudConfig` | `string` |  |  |
| `vmwarevsphereMachineConfig.cloundinit` | `string` |  |  |
| `vmwarevsphereMachineConfig.contentLibrary` | `string` |  |  |
| `vmwarevsphereMachineConfig.cpuCount` | `string` |  |  |
| `vmwarevsphereMachineConfig.creationType` | `string` |  |  |
| `vmwarevsphereMachineConfig.customAttribute` | `[]string` |  |  |
| `vmwarevsphereMachineConfig.datastoreCluster` | `string` |  |  |
| `vmwarevsphereMachineConfig.diskSize` | `string` |  |  |
| `vmwarevsphereMachineConfig.memorySize` | `string` |  |  |
| `vmwarevsphereMachineConfig.network` | `[]string` |  |  |
| `vmwarevsphereMachineConfig.gracefulShutdownTimeout` | `string` |  |  |
| `vmwarevsphereMachineConfig.os` | `string` |  |  |
| `vmwarevsphereMachineConfig.sshPassword` | `string` |  |  |
| `vmwarevsphereMachineConfig.sshPort` | `string` |  |  |
| `vmwarevsphereMachineConfig.sshUser` | `string` |  |  |
| `vmwarevsphereMachineConfig.sshUserGroup` | `string` |  |  |
| `vmwarevsphereMachineConfig.tag` | `[]string` |  |  |
| `vmwarevsphereMachineConfig.vappIpallocationplicy` | `string` |  |  |
| `vmwarevsphereMachineConfig.vappIpprotocol` | `string` |  |  |
| `vmwarevsphereMachineConfig.vappProperty` | `[]string` |  |  |
| `vmwarevsphereMachineConfig.vappTransport` | `string` |  |  |
| `hostsystem` | `string` |  |  |
| `datacenter` | `string` |  |  |
| `datastore` | `string` |  |  |
| `datastoreURL` | `string` |  |  |
| `folder` | `string` |  |  |
| `pool` | `string` |  |  |

## `alibabaCredentials`

Go type: `shepherd/extensions/cloudcredentials.AlibabaCredentialConfig` · loaded by test packages: 8 (e.g. `validation/auth/metaproxy`, `validation/harvester`, `validation/longhorn`, `validation/provisioning/k3s`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `accessKeyId` | `string` |  |  |
| `accessKeySecret` | `string` |  |  |

## `azureCredentials`

Go type: `shepherd/extensions/cloudcredentials.AzureCredentialConfig` · loaded by test packages: 8 (e.g. `validation/auth/metaproxy`, `validation/harvester`, `validation/longhorn`, `validation/provisioning/k3s`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `clientId` | `string` |  |  |
| `clientSecret` | `string` |  |  |
| `subscriptionId` | `string` |  |  |
| `environment` | `string` |  |  |

## `digitalOceanCredentials`

Go type: `shepherd/extensions/cloudcredentials.DigitalOceanCredentialConfig` · loaded by test packages: 8 (e.g. `validation/auth/metaproxy`, `validation/harvester`, `validation/longhorn`, `validation/provisioning/k3s`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `accessToken` | `string` |  |  |

## `googleCredentials`

Go type: `shepherd/extensions/cloudcredentials.GoogleCredentialConfig` · loaded by test packages: 8 (e.g. `validation/auth/metaproxy`, `validation/harvester`, `validation/longhorn`, `validation/provisioning/k3s`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `authEncodedJson` | `string` |  |  |

## `harvesterCredentials`

Go type: `shepherd/extensions/cloudcredentials.HarvesterCredentialConfig` · loaded by test packages: 8 (e.g. `validation/auth/metaproxy`, `validation/harvester`, `validation/longhorn`, `validation/provisioning/k3s`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `clusterId` | `string` |  |  |
| `clusterType` | `string` |  |  |
| `kubeconfigContent` | `string` |  |  |

## `linodeCredentials`

Go type: `shepherd/extensions/cloudcredentials.LinodeCredentialConfig` · loaded by test packages: 8 (e.g. `validation/auth/metaproxy`, `validation/harvester`, `validation/longhorn`, `validation/provisioning/k3s`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `token` | `string` |  |  |

## `vmwarevsphereCredentials`

Go type: `shepherd/extensions/cloudcredentials.VmwarevsphereCredentialConfig` · loaded by test packages: 8 (e.g. `validation/auth/metaproxy`, `validation/harvester`, `validation/longhorn`, `validation/provisioning/k3s`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `password` | `string` |  |  |
| `username` | `string` |  |  |
| `vcenter` | `string` |  |  |
| `vcenterPort` | `string` |  |  |

## `provisioningInput`

Go type: `actions/provisioninginput.Config` · loaded by test packages: 7 (e.g. `validation/charts/backup_restore`, `validation/fleet`, `validation/fleet/provisioning`, `validation/fleet/provisioning/airgap`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `machinePools` | `[]MachinePools` |  | yes |
| `machinePools.machinePoolConfig` | `machinepools.MachinePoolConfig` | `[]` |  |
| `machinePools.machinePoolConfig.name` | `string` |  | yes |
| `machinePools.machinePoolConfig.drainBeforeDelete` | `bool` |  | yes |
| `machinePools.machinePoolConfig.hostnameLengthLimit` | `int` | `0` |  |
| `machinePools.machinePoolConfig.nodeStartupTimeout` | `*metav1.Duration` |  | yes |
| `machinePools.machinePoolConfig.unhealthyNodeTimeout` | `*metav1.Duration` |  | yes |
| `machinePools.machinePoolConfig.maxUnhealthy` | `*string` |  | yes |
| `machinePools.machinePoolConfig.unhealthyRange` | `*string` |  | yes |
| `machinePools.machinePoolConfig.autoscalingMinSize` | `*int32` |  | yes |
| `machinePools.machinePoolConfig.autoscalingMaxSize` | `*int32` |  | yes |
| `machinePools.isSecure` | `bool` | `false` |  |
| `cloudProvider` | `string` |  | yes |
| `enableNetworkPolicy` | `bool` |  | yes |
| `providers` | `[]string` |  | yes |
| `nodeProviders` | `[]string` |  | yes |
| `hardened` | `bool` |  | yes |
| `compliance` | `bool` |  | yes |
| `addonConfig` | `*AddOnConfig` |  | yes |
| `addonConfig.chartValues` | `*rkev1.GenericMap` |  | yes |
| `addonConfig.additionalManifest` | `string` |  | yes |
| `k3sKubernetesVersion` | `[]string` |  | yes |
| `rke2KubernetesVersion` | `[]string` |  | yes |
| `cni` | `[]string` |  | yes |
| `psact` | `string` |  | yes |
| `pni` | `bool` |  | yes |
| `agentEnvVars` | `[]rkev1.EnvVar` |  | yes |
| `clusterAgent` | `*management.AgentDeploymentCustomization` |  | yes |
| `clusterAgent.appendTolerations` | `[]Toleration` |  | yes |
| `clusterAgent.appendTolerations.effect` | `string` |  | yes |
| `clusterAgent.appendTolerations.key` | `string` |  | yes |
| `clusterAgent.appendTolerations.operator` | `string` |  | yes |
| `clusterAgent.appendTolerations.tolerationSeconds` | `*int64` |  | yes |
| `clusterAgent.appendTolerations.value` | `string` |  | yes |
| `clusterAgent.overrideAffinity` | `*Affinity` |  | yes |
| `clusterAgent.overrideAffinity.nodeAffinity` | `*NodeAffinity` |  | yes |
| `clusterAgent.overrideAffinity.podAffinity` | `*PodAffinity` |  | yes |
| `clusterAgent.overrideAffinity.podAntiAffinity` | `*PodAntiAffinity` |  | yes |
| `clusterAgent.overrideResourceRequirements` | `*ResourceRequirements` |  | yes |
| `clusterAgent.overrideResourceRequirements.claims` | `[]ResourceClaim` |  | yes |
| `clusterAgent.overrideResourceRequirements.limits` | `map[string]string` |  | yes |
| `clusterAgent.overrideResourceRequirements.requests` | `map[string]string` |  | yes |
| `clusterAgent.schedulingCustomization` | `*AgentSchedulingCustomization` |  | yes |
| `clusterAgent.schedulingCustomization.podDisruptionBudget` | `*PodDisruptionBudgetSpec` |  | yes |
| `clusterAgent.schedulingCustomization.priorityClass` | `*PriorityClassSpec` |  | yes |
| `fleetAgent` | `*management.AgentDeploymentCustomization` |  | yes |
| `fleetAgent.appendTolerations` | `[]Toleration` |  | yes |
| `fleetAgent.appendTolerations.effect` | `string` |  | yes |
| `fleetAgent.appendTolerations.key` | `string` |  | yes |
| `fleetAgent.appendTolerations.operator` | `string` |  | yes |
| `fleetAgent.appendTolerations.tolerationSeconds` | `*int64` |  | yes |
| `fleetAgent.appendTolerations.value` | `string` |  | yes |
| `fleetAgent.overrideAffinity` | `*Affinity` |  | yes |
| `fleetAgent.overrideAffinity.nodeAffinity` | `*NodeAffinity` |  | yes |
| `fleetAgent.overrideAffinity.podAffinity` | `*PodAffinity` |  | yes |
| `fleetAgent.overrideAffinity.podAntiAffinity` | `*PodAntiAffinity` |  | yes |
| `fleetAgent.overrideResourceRequirements` | `*ResourceRequirements` |  | yes |
| `fleetAgent.overrideResourceRequirements.claims` | `[]ResourceClaim` |  | yes |
| `fleetAgent.overrideResourceRequirements.limits` | `map[string]string` |  | yes |
| `fleetAgent.overrideResourceRequirements.requests` | `map[string]string` |  | yes |
| `fleetAgent.schedulingCustomization` | `*AgentSchedulingCustomization` |  | yes |
| `fleetAgent.schedulingCustomization.podDisruptionBudget` | `*PodDisruptionBudgetSpec` |  | yes |
| `fleetAgent.schedulingCustomization.priorityClass` | `*PriorityClassSpec` |  | yes |
| `etcd` | `*rkev1.ETCD` |  | yes |
| `labelsAndAnnotations` | `*LabelsAndAnnotations` |  | yes |
| `labelsAndAnnotations.labels` | `map[string]string` |  | yes |
| `labelsAndAnnotations.annotations` | `map[string]string` |  | yes |
| `networking` | `*Networking` |  | yes |
| `networking.clusterCIDR` | `string` |  | yes |
| `networking.clusterDNS` | `string` |  | yes |
| `networking.clusterDomain` | `string` |  | yes |
| `networking.serviceCIDR` | `string` |  | yes |
| `networking.nodePortServicePortRange` | `string` |  | yes |
| `networking.tlsSan` | `[]string` |  | yes |
| `networking.localClusterAuthEndpoint` | `*rkev1.LocalClusterAuthEndpoint` |  | yes |
| `networking.stackPreference` | `string` |  | yes |
| `registries` | `*Registries` |  | yes |
| `registries.rke2Registries` | `*rkev1.Registry` |  | yes |
| `registries.rke2Password` | `string` |  | yes |
| `registries.rke2Username` | `string` |  | yes |
| `upgradeStrategy` | `*rkev1.ClusterUpgradeStrategy` |  | yes |
| `advanced` | `*Advanced` |  | yes |
| `advanced.machineSelectors` | `*[]rkev1.RKESystemConfig` |  | yes |
| `advanced.machineGlobalConfig` | `*rkev1.GenericMap` |  | yes |
| `advanced.kubeControllerManagerArgs` | `[]string` |  | yes |
| `advanced.kubeSchedulerArgs` | `[]string` |  | yes |
| `advanced.kubeAPIServerArgs` | `[]string` |  | yes |
| `advanced.dataDirectories` | `*rkev1.DataDirectories` |  | yes |
| `clusterSSHTests` | `[]SSHTestCase` |  | yes |
| `criDockerd` | `bool` |  | yes |
| `pathToRepo` | `string` |  |  |
| `ipv6Cluster` | `bool` | `false` |  |
| `bastionUser` | `string` | `""` |  |
| `bastionWindowsUser` | `string` | `""` |  |
| `mixedArchitecture` | `bool` | `false` |  |

## `workloadConfigs`

Go type: `actions/workloads.Workloads` · loaded by test packages: 7 (e.g. `validation/networking/connectivity`, `validation/provisioning/os`, `validation/snapshot/capipnp/k3s`, `validation/snapshot/capipnp/rke2`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `deployment` | `*appv1.Deployment` |  | yes |
| `daemonset` | `*appv1.DaemonSet` |  | yes |
| `cronjob` | `*batchv1.CronJob` |  | yes |
| `job` | `*batchv1.Job` |  | yes |
| `statefulset` | `*appv1.StatefulSet` |  | yes |
| `pod` | `*corev1.Pod` |  | yes |
| `isWindows` | `bool` |  | yes |

## `snapshotInput`

Go type: `actions/etcdsnapshot.Config` · loaded by test packages: 6 (e.g. `validation/encryptionkeyrotation/k3s`, `validation/encryptionkeyrotation/rke2`, `validation/snapshot/capipnp/k3s`, `validation/snapshot/capipnp/rke2`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `upgradeKubernetesVersion` | `string` |  |  |
| `snapshotRestore` | `string` |  |  |
| `restoreMode` | `string` |  |  |
| `controlPlaneConcurrencyValue` | `string` |  |  |
| `controlPlaneUnavailableValue` | `string` |  |  |
| `workerConcurrencyValue` | `string` |  |  |
| `workerUnavailableValue` | `string` |  |  |
| `recurringRestores` | `int` |  |  |

## `openLdapAuthInput`

Go type: `actions/auth.AuthConfig` · loaded by test packages: 4 (e.g. `validation/auth/kubeapiauth`, `validation/auth/provider/openldap`, `validation/auth/scim`, `validation/auth/users`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `group` | `string` |  |  |
| `users` | `[]User` |  |  |
| `users.Username` | `string` |  |  |
| `users.Password` | `string` |  |  |
| `users.PrincipalName` | `string` |  |  |
| `nestedGroup` | `string` |  |  |
| `nestedUsers` | `[]User` |  |  |
| `nestedUsers.Username` | `string` |  |  |
| `nestedUsers.Password` | `string` |  |  |
| `nestedUsers.PrincipalName` | `string` |  |  |
| `doubleNestedGroup` | `string` |  |  |
| `doubleNestedUsers` | `[]User` |  |  |
| `doubleNestedUsers.Username` | `string` |  |  |
| `doubleNestedUsers.Password` | `string` |  |  |
| `doubleNestedUsers.PrincipalName` | `string` |  |  |
| `tripleNestedGroup` | `string` |  |  |
| `tripleNestedUsers` | `[]User` |  |  |
| `tripleNestedUsers.Username` | `string` |  |  |
| `tripleNestedUsers.Password` | `string` |  |  |
| `tripleNestedUsers.PrincipalName` | `string` |  |  |
| `noGroupUser` | `User` |  |  |
| `noGroupUser.Username` | `string` |  |  |
| `noGroupUser.Password` | `string` |  |  |
| `noGroupUser.PrincipalName` | `string` |  |  |

## `activeDirectoryAuthInput`

Go type: `actions/auth.AuthConfig` · loaded by test packages: 2 (e.g. `validation/auth/kubeapiauth`, `validation/auth/provider/activedirectory`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `group` | `string` |  |  |
| `users` | `[]User` |  |  |
| `users.Username` | `string` |  |  |
| `users.Password` | `string` |  |  |
| `users.PrincipalName` | `string` |  |  |
| `nestedGroup` | `string` |  |  |
| `nestedUsers` | `[]User` |  |  |
| `nestedUsers.Username` | `string` |  |  |
| `nestedUsers.Password` | `string` |  |  |
| `nestedUsers.PrincipalName` | `string` |  |  |
| `doubleNestedGroup` | `string` |  |  |
| `doubleNestedUsers` | `[]User` |  |  |
| `doubleNestedUsers.Username` | `string` |  |  |
| `doubleNestedUsers.Password` | `string` |  |  |
| `doubleNestedUsers.PrincipalName` | `string` |  |  |
| `tripleNestedGroup` | `string` |  |  |
| `tripleNestedUsers` | `[]User` |  |  |
| `tripleNestedUsers.Username` | `string` |  |  |
| `tripleNestedUsers.Password` | `string` |  |  |
| `tripleNestedUsers.PrincipalName` | `string` |  |  |
| `noGroupUser` | `User` |  |  |
| `noGroupUser.Username` | `string` |  |  |
| `noGroupUser.Password` | `string` |  |  |
| `noGroupUser.PrincipalName` | `string` |  |  |

## `corralConfigs`

Go type: `shepherd/clients/corral.Configs` · loaded by test packages: 2 (e.g. `validation/fleet/provisioning/airgap`, `validation/standalone`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `corralConfigVars` | `map[string]string` |  |  |
| `corralConfigUser` | `string` | `jenkauto` |  |
| `corralSSHPath` | `string` | `/root/.ssh/public.pub` |  |

## `corralPackages`

Go type: `shepherd/clients/corral.Packages` · loaded by test packages: 2 (e.g. `validation/fleet/provisioning/airgap`, `validation/standalone`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `corralPackageImages` | `map[string]string` |  |  |
| `hasCleanup` | `bool` | `true` |  |
| `hasDebug` | `bool` | `false` |  |
| `hasCustomRepo` | `string` |  |  |

## `longhorn`

Go type: `interoperability/longhorn.TestConfig` · loaded by test packages: 2 (e.g. `validation/longhorn`, `validation/longhorn/chartinstall`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `testProject` | `string` |  |  |
| `testStorageClass` | `string` |  |  |

## `qaInfraAutomation`

Go type: `interoperability/qainfraautomation/config.Config` · loaded by test packages: 2 (e.g. `validation/neuvector`, `validation/pipeline/rancherha/install`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `workspace` | `string` |  |  |
| `harvester` | `*HarvesterConfig` |  | yes |
| `harvester.kubeConfigPath` | `string` |  |  |
| `harvester.sshKeyName` | `string` |  |  |
| `harvester.sshUser` | `string` |  | yes |
| `harvester.networkName` | `string` |  | yes |
| `harvester.imageId` | `string` |  | yes |
| `harvester.namespace` | `string` |  | yes |
| `harvester.generateName` | `string` |  | yes |
| `harvester.cpu` | `int` |  | yes |
| `harvester.memory` | `string` |  | yes |
| `harvester.diskSize` | `string` |  | yes |
| `harvester.createLoadbalancer` | `bool` |  | yes |
| `harvester.backendNetworkName` | `string` |  | yes |
| `harvester.subnetCidr` | `string` |  | yes |
| `harvester.gatewayIp` | `string` |  | yes |
| `harvester.rangeIpStart` | `string` |  | yes |
| `harvester.rangeIpEnd` | `string` |  | yes |
| `harvester.ippoolName` | `string` |  | yes |
| `aws` | `*AWSConfig` |  | yes |
| `aws.accessKey` | `string` |  |  |
| `aws.secretKey` | `string` |  |  |
| `aws.region` | `string` |  |  |
| `aws.ami` | `string` |  |  |
| `aws.sshUser` | `string` |  |  |
| `aws.awsSSHKeyName` | `string` |  |  |
| `aws.instanceType` | `string` |  |  |
| `aws.vpc` | `string` |  |  |
| `aws.subnet` | `string` |  |  |
| `aws.securityGroups` | `[]string` |  |  |
| `aws.volumeSize` | `int` |  | yes |
| `aws.volumeType` | `string` |  | yes |
| `aws.hostnamePrefix` | `string` |  | yes |
| `aws.route53Zone` | `string` |  |  |
| `aws.airgapSetup` | `bool` |  | yes |
| `aws.proxySetup` | `bool` |  | yes |
| `customCluster` | `*CustomClusterConfig` |  | yes |
| `customCluster.kubernetesVersion` | `string` |  |  |
| `customCluster.generateName` | `string` |  | yes |
| `customCluster.isNetworkPolicy` | `bool` |  | yes |
| `customCluster.psa` | `string` |  | yes |
| `customCluster.harden` | `bool` |  | yes |
| `customCluster.nodes` | `[]CustomClusterNodeGroup` |  |  |
| `customCluster.nodes.count` | `int` |  |  |
| `customCluster.nodes.role` | `[]string` |  |  |
| `standaloneCluster` | `*StandaloneClusterConfig` |  | yes |
| `standaloneCluster.kubernetesVersion` | `string` |  |  |
| `standaloneCluster.cni` | `string` |  | yes |
| `standaloneCluster.channel` | `string` |  | yes |
| `standaloneCluster.kubeconfigOutputPath` | `string` |  |  |
| `standaloneCluster.serverFlags` | `string` |  | yes |
| `standaloneCluster.optionalFiles` | `[]OptionalFile` |  | yes |
| `standaloneCluster.optionalFiles.path` | `string` |  |  |
| `standaloneCluster.optionalFiles.url` | `string` |  | yes |
| `standaloneCluster.nodes` | `[]CustomClusterNodeGroup` |  |  |
| `standaloneCluster.nodes.count` | `int` |  |  |
| `standaloneCluster.nodes.role` | `[]string` |  |  |
| `rancherCluster` | `*RancherClusterConfig` |  | yes |
| `rancherCluster.kubernetesVersion` | `string` |  |  |
| `rancherCluster.generateName` | `string` |  | yes |
| `rancherCluster.isNetworkPolicy` | `bool` |  | yes |
| `rancherCluster.psa` | `string` |  | yes |
| `rancherCluster.cloudProvider` | `string` |  |  |
| `rancherCluster.machinePools` | `[]RancherMachinePool` |  | yes |
| `rancherCluster.machinePools.controlPlaneRole` | `bool` |  | yes |
| `rancherCluster.machinePools.workerRole` | `bool` |  | yes |
| `rancherCluster.machinePools.etcdRole` | `bool` |  | yes |
| `rancherCluster.machinePools.quantity` | `int` |  | yes |
| `rancherCluster.nodeConfig` | `map[string]interface{}` |  |  |
| `rancherInstall` | `*RancherInstallConfig` |  | yes |
| `rancherInstall.existingKubeconfig` | `string` |  | yes |
| `rancherInstall.chartVersion` | `string` |  | yes |
| `rancherInstall.imageTag` | `string` |  | yes |
| `rancherInstall.helmRepo` | `string` |  | yes |
| `rancherInstall.helmRepoURL` | `string` |  | yes |
| `rancherInstall.certManagerVersion` | `string` |  | yes |
| `rancherInstall.tlsSource` | `string` |  | yes |
| `rancherInstall.tlsCertPath` | `string` |  | yes |
| `rancherInstall.tlsKeyPath` | `string` |  | yes |
| `rancherInstall.tlsCACertPath` | `string` |  | yes |
| `rancherInstall.letsEncryptEmail` | `string` |  | yes |
| `rancherInstall.bootstrapPassword` | `string` |  | yes |
| `rancherInstall.password` | `string` |  | yes |
| `rancherInstall.extraHelmValues` | `map[string]interface{}` |  | yes |
| `rancherInstall.cleanup` | `*bool` |  | yes |
| `ansible` | `*AnsibleConfig` |  | yes |
| `ansible.configPath` | `string` |  | yes |

## `registryInput`

Go type: `actions/kubeapi/secrets.Config` · loaded by test packages: 2 (e.g. `validation/projects`, `validation/rbac/secrets`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `name` | `string` | `quay.io` |  |
| `username` | `string` | `""` |  |
| `password` | `string` | `""` |  |

## `stackstateConfigs`

Go type: `interoperability/observability.StackStateConfig` · loaded by test packages: 2 (e.g. `validation/observability`, `validation/observability/rbac`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `serviceToken` | `string` |  |  |
| `url` | `string` |  |  |
| `clusterApiKey` | `string` |  |  |
| `upgradeVersion` | `string` |  |  |
| `license` | `string` |  |  |
| `adminPassword` | `string` |  |  |

## `templateChart`

Go type: `actions/provisioninginput.TemplateConfig` · loaded by test packages: 2 (e.g. `validation/provisioning/k3s`, `validation/provisioning/rke2`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `repo` | `*v1.ClusterRepo` |  | yes |
| `templateName` | `string` |  | yes |
| `templateProvider` | `string` |  | yes |
| `templateValues` | `map[string]any` |  | yes |

## `upgradeInput`

Go type: `actions/upgradeinput.Config` · loaded by test packages: 2 (e.g. `validation/upgrade`, `validation/upgrade/local`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `clusters` | `[]Cluster` | `[]` |  |
| `clusters.name` | `string` | `""` |  |
| `clusters.versionToUpgrade` | `string` | `""` |  |
| `clusters.enabledFeatures` | `Features` | `""` |  |
| `clusters.enabledFeatures.chart` | `*bool` | `false` |  |
| `clusters.enabledFeatures.ingress` | `*bool` | `false` |  |
| `clusters.provisioningInput` | `provisioninginput.Config` |  |  |

## `aksClusterConfig`

Go type: `shepherd/extensions/clusters/aks.ClusterConfig` · loaded by test packages: 1 (e.g. `validation/provisioning/hosted`)

Required by defaults files: `aksClusterConfig.dnsPrefix`, `aksClusterConfig.resourceGroup`

| Field | Type | Default | omitempty |
|---|---|---|---|
| `authBaseUrl` | `*string` |  | yes |
| `authorizedIpRanges` | `*[]string` |  | yes |
| `azureCredentialSecret` | `string` |  |  |
| `baseUrl` | `*string` |  | yes |
| `dnsPrefix` | `*string` |  | yes |
| `httpApplicationRouting` | `*bool` |  | yes |
| `kubernetesVersion` | `*string` |  | yes |
| `linuxAdminUsername` | `*string` |  | yes |
| `sshPublicKey` | `*string` |  | yes |
| `loadBalancerSku` | `*string` |  | yes |
| `logAnalyticsWorkspaceGroup` | `*string` |  | yes |
| `logAnalyticsWorkspaceName` | `*string` |  | yes |
| `managedIdentity` | `**bool` |  | yes |
| `monitoring` | `*bool` |  | yes |
| `dnsServiceIp` | `*string` |  | yes |
| `dockerBridgeCidr` | `*string` |  | yes |
| `networkPlugin` | `*string` |  | yes |
| `podCidr` | `*string` |  | yes |
| `networkPolicy` | `*string` |  | yes |
| `serviceCidr` | `*string` |  | yes |
| `nodePools` | `*[]NodePool` |  | yes |
| `nodePools.availabilityZones` | `*[]string` |  | yes |
| `nodePools.enableAutoScaling` | `*bool` |  | yes |
| `nodePools.maxPods` | `*int64` |  | yes |
| `nodePools.maxSurge` | `string` |  | yes |
| `nodePools.maxCount` | `*int64` |  | yes |
| `nodePools.minCount` | `*int64` |  | yes |
| `nodePools.mode` | `string` |  |  |
| `nodePools.name` | `*string` |  | yes |
| `nodePools.nodeCount` | `*int64` |  | yes |
| `nodePools.nodeLabels` | `map[string]string` |  | yes |
| `nodePools.nodeTaints` | `[]string` |  | yes |
| `nodePools.orchestratorVersion` | `*string` |  | yes |
| `nodePools.osDiskSizeGB` | `*int64` |  | yes |
| `nodePools.osDiskType` | `string` |  |  |
| `nodePools.osType` | `string` |  |  |
| `nodePools.vmSize` | `string` |  |  |
| `nodePools.vnetSubnetID` | `*string` |  | yes |
| `nodeResourceGroup` | `*string` |  | yes |
| `outboundType` | `*string` |  | yes |
| `privateCluster` | `*bool` |  | yes |
| `privateDnsZone` | `*string` |  | yes |
| `resourceGroup` | `string` |  |  |
| `resourceLocation` | `string` |  |  |
| `subnet` | `*string` |  | yes |
| `tags` | `map[string]string` |  |  |
| `userAssignedIdentity` | `*string` |  | yes |
| `virtualNetwork` | `*string` |  | yes |
| `virtualNetworkResourceGroup` | `*string` |  | yes |

## `backupRestoreInput`

Go type: `interoperability/charts.BackupRestoreConfig` · loaded by test packages: 1 (e.g. `validation/charts/backup_restore`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `backupName` | `string` |  |  |
| `s3BucketName` | `string` |  |  |
| `s3FolderName` | `string` |  |  |
| `s3Region` | `string` |  |  |
| `s3Endpoint` | `string` |  |  |
| `volumeName` | `string` |  |  |
| `credentialSecretNamespace` | `string` |  |  |
| `resourceSetName` | `string` |  |  |
| `prune` | `bool` |  |  |
| `accessKey` | `string` |  |  |
| `secretKey` | `string` |  |  |
| `clusterNamespace` | `string` |  |  |

## `eksClusterConfig`

Go type: `shepherd/extensions/clusters/eks.ClusterConfig` · loaded by test packages: 1 (e.g. `validation/provisioning/hosted`)

Required by defaults files: `eksClusterConfig.nodeGroups.nodegroupName`

| Field | Type | Default | omitempty |
|---|---|---|---|
| `ebsCSIDriver` | `*bool` |  | yes |
| `kmsKey` | `*string` |  | yes |
| `kubernetesVersion` | `*string` |  | yes |
| `loggingTypes` | `[]string` |  |  |
| `nodeGroups` | `*[]NodeGroupConfig` |  | yes |
| `nodeGroups.arm` | `*bool` |  | yes |
| `nodeGroups.desiredSize` | `*int64` |  | yes |
| `nodeGroups.diskSize` | `*int64` |  | yes |
| `nodeGroups.ec2SshKey` | `*string` |  | yes |
| `nodeGroups.gpu` | `*bool` |  | yes |
| `nodeGroups.imageId` | `*string` |  | yes |
| `nodeGroups.instanceType` | `*string` |  | yes |
| `nodeGroups.labels` | `map[string]string` |  |  |
| `nodeGroups.launchTemplate` | `*LaunchTemplateConfig` |  | yes |
| `nodeGroups.launchTemplate.id` | `*string` |  | yes |
| `nodeGroups.launchTemplate.name` | `*string` |  | yes |
| `nodeGroups.launchTemplate.version` | `*int64` |  | yes |
| `nodeGroups.maxSize` | `*int64` |  | yes |
| `nodeGroups.minSize` | `*int64` |  | yes |
| `nodeGroups.nodeRole` | `*string` |  | yes |
| `nodeGroups.nodegroupName` | `*string` |  | yes |
| `nodeGroups.requestSpotInstances` | `*bool` |  | yes |
| `nodeGroups.resourceTags` | `map[string]string` |  |  |
| `nodeGroups.spotInstanceTypes` | `[]string` |  |  |
| `nodeGroups.subnets` | `[]string` |  |  |
| `nodeGroups.tags` | `map[string]string` |  |  |
| `nodeGroups.userData` | `*string` |  | yes |
| `nodeGroups.version` | `*string` |  | yes |
| `privateAccess` | `*bool` |  | yes |
| `publicAccess` | `*bool` |  | yes |
| `publicAccessSources` | `[]string` |  |  |
| `region` | `string` |  |  |
| `secretsEncryption` | `*bool` |  | yes |
| `securityGroups` | `[]string` |  |  |
| `serviceRole` | `*string` |  | yes |
| `subnets` | `[]string` |  |  |
| `tags` | `map[string]string` |  |  |

## `gkeClusterConfig`

Go type: `shepherd/extensions/clusters/gke.ClusterConfig` · loaded by test packages: 1 (e.g. `validation/provisioning/hosted`)

Required by defaults files: `gkeClusterConfig.nodePools.name`

| Field | Type | Default | omitempty |
|---|---|---|---|
| `autopilotConfig` | `*AutopilotConfig` |  | yes |
| `autopilotConfig.enabled` | `bool` |  | yes |
| `clusterAddons` | `*ClusterAddons` |  | yes |
| `clusterAddons.httpLoadBalancing` | `bool` |  |  |
| `clusterAddons.horizontalPodAutoscaling` | `bool` |  |  |
| `clusterAddons.networkPolicyConfig` | `bool` |  |  |
| `clusterIpv4Cidr` | `*string` |  | yes |
| `customerManagedEncryptionKey` | `*CMEKConfig` |  | yes |
| `customerManagedEncryptionKey.keyName` | `string` |  | yes |
| `customerManagedEncryptionKey.ringName` | `string` |  | yes |
| `enableKubernetesAlpha` | `*bool` |  | yes |
| `ipAllocationPolicy` | `*IPAllocationPolicy` |  | yes |
| `ipAllocationPolicy.clusterIpv4CidrBlock` | `string` |  |  |
| `ipAllocationPolicy.clusterSecondaryRangeName` | `string` |  |  |
| `ipAllocationPolicy.createSubnetwork` | `bool` |  |  |
| `ipAllocationPolicy.nodeIpv4CidrBlock` | `string` |  |  |
| `ipAllocationPolicy.servicesIpv4CidrBlock` | `string` |  |  |
| `ipAllocationPolicy.servicesSecondaryRangeName` | `string` |  |  |
| `ipAllocationPolicy.subnetworkName` | `string` |  |  |
| `ipAllocationPolicy.useIpAliases` | `bool` |  |  |
| `kubernetesVersion` | `*string` |  | yes |
| `labels` | `map[string]string` |  |  |
| `locations` | `[]string` |  |  |
| `loggingService` | `*string` |  | yes |
| `maintenanceWindow` | `*string` |  | yes |
| `masterAuthorizedNetworks` | `*MasterAuthorizedNetworksConfig` |  | yes |
| `masterAuthorizedNetworks.cidrBlocks` | `[]CidrBlock` |  |  |
| `masterAuthorizedNetworks.cidrBlocks.cidrBlock` | `string` |  |  |
| `masterAuthorizedNetworks.cidrBlocks.displayName` | `string` |  |  |
| `masterAuthorizedNetworks.enabled` | `bool` |  |  |
| `monitoringService` | `*string` |  | yes |
| `network` | `*string` |  | yes |
| `networkPolicyEnabled` | `*bool` |  | yes |
| `nodePools` | `[]NodePool` |  |  |
| `nodePools.autoscaling` | `*Autoscaling` |  | yes |
| `nodePools.autoscaling.enabled` | `bool` |  |  |
| `nodePools.autoscaling.maxNodeCount` | `int64` |  |  |
| `nodePools.autoscaling.minNodeCount` | `int64` |  |  |
| `nodePools.config` | `*NodeConfig` |  | yes |
| `nodePools.config.diskSizeGb` | `int64` |  |  |
| `nodePools.config.diskType` | `string` |  |  |
| `nodePools.config.imageType` | `string` |  |  |
| `nodePools.config.labels` | `map[string]string` |  |  |
| `nodePools.config.localSsdCount` | `int64` |  |  |
| `nodePools.config.machineType` | `string` |  |  |
| `nodePools.config.oauthScopes` | `[]string` |  |  |
| `nodePools.config.preemptible` | `bool` |  |  |
| `nodePools.config.tags` | `[]string` |  |  |
| `nodePools.config.taints` | `[]NodeTaintConfig` |  |  |
| `nodePools.initialNodeCount` | `*int64` |  | yes |
| `nodePools.management` | `*NodePoolManagement` |  | yes |
| `nodePools.management.autoRepair` | `bool` |  |  |
| `nodePools.management.autoUpgrade` | `bool` |  |  |
| `nodePools.maxPodsConstraint` | `*int64` |  | yes |
| `nodePools.name` | `*string` |  | yes |
| `nodePools.version` | `*string` |  | yes |
| `privateClusterConfig` | `*PrivateClusterConfig` |  | yes |
| `privateClusterConfig.enablePrivateEndpoint` | `bool` |  |  |
| `privateClusterConfig.enablePrivateNodes` | `bool` |  |  |
| `privateClusterConfig.masterIpv4CidrBlock` | `string` |  |  |
| `projectID` | `string` |  |  |
| `region` | `string` |  |  |
| `releaseChannel` | `*string` |  | yes |
| `subnetwork` | `*string` |  | yes |
| `zone` | `string` |  |  |

## `harvester`

Go type: `shepherd/clients/harvester.Config` · loaded by test packages: 1 (e.g. `validation/harvester`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `host` | `string` |  |  |
| `adminToken` | `string` |  |  |
| `adminPassword` | `string` |  |  |
| `insecure` | `*bool` | `true` |  |
| `cleanup` | `*bool` | `true` |  |

## `metaProxyInput`

Go type: `actions/kubeapi/metaproxy.Input` · loaded by test packages: 1 (e.g. `validation/auth/metaproxy`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `echoHost` | `string` |  |  |
| `echoPath` | `string` |  |  |
| `echoScheme` | `string` |  |  |
| `digestPath` | `string` |  |  |
| `postPath` | `string` |  |  |

## `monitoringTest`

Go type: `actions/monitoring.MonitoringTestConfig` · loaded by test packages: 1 (e.g. `validation/charts`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `webhookReceiverImage` | `string` |  | yes |
| `skipWebhookReceiver` | `bool` |  | yes |
| `nodeAddressPreference` | `[]string` |  | yes |

## `neuvectorTest`

Go type: `actions/neuvector.NeuVectorTestConfig` · loaded by test packages: 1 (e.g. `validation/neuvector`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `uiPluginChartsURL` | `string` |  | yes |
| `uiPluginChartsBranch` | `string` |  | yes |
| `skipUIExtension` | `bool` |  | yes |

## `oidc`

Go type: `shepherd/clients/rancher/auth/oidc.Config` · loaded by test packages: 1 (e.g. `validation/auth/oidc`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `clientName` | `string` |  |  |
| `redirectURI` | `string` |  |  |
| `scopes` | `[]string` |  |  |
| `tokenExpirationSeconds` | `int` |  |  |
| `refreshTokenExpirationSeconds` | `int` |  |  |
| `adminUsername` | `string` |  |  |
| `adminPassword` | `string` |  |  |

## `prime`

Go type: `actions/prime.Config` · loaded by test packages: 1 (e.g. `validation/postrelease`)

Required by defaults files: `prime.brand`, `prime.rancherVersion`, `prime.registry`

| Field | Type | Default | omitempty |
|---|---|---|---|
| `brand` | `string` |  |  |
| `gitCommit` | `string` |  |  |
| `isPrime` | `bool` | `false` |  |
| `registry` | `string` |  |  |
| `sccRegistrationCode` | `string` |  |  |
| `sccRegistrationType` | `string` |  |  |

## `rbacInput`

Go type: `actions/rbac.Config` · loaded by test packages: 1 (e.g. `validation/rbac`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `role` | `Role` |  |  |
| `username` | `string` |  |  |
| `password` | `string` |  |  |

## `scalingInput`

Go type: `actions/scalinginput.Config` · loaded by test packages: 1 (e.g. `validation/nodescaling/hosted`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `machinePools` | `*MachinePools` |  |  |
| `machinePools.nodeRoles` | `*machinepools.NodeRoles` |  |  |
| `machinePools.nodeRoles.controlplane` | `bool` |  | yes |
| `machinePools.nodeRoles.etcd` | `bool` |  | yes |
| `machinePools.nodeRoles.worker` | `bool` |  | yes |
| `machinePools.nodeRoles.windows` | `bool` |  | yes |
| `machinePools.nodeRoles.quantity` | `int32` |  |  |
| `machinePools.isSecure` | `bool` | `false` |  |
| `aksNodePool` | `*aks.NodePool` |  |  |
| `aksNodePool.availabilityZones` | `*[]string` |  | yes |
| `aksNodePool.enableAutoScaling` | `*bool` |  | yes |
| `aksNodePool.maxPods` | `*int64` |  | yes |
| `aksNodePool.maxSurge` | `string` |  | yes |
| `aksNodePool.maxCount` | `*int64` |  | yes |
| `aksNodePool.minCount` | `*int64` |  | yes |
| `aksNodePool.mode` | `string` |  |  |
| `aksNodePool.name` | `*string` |  | yes |
| `aksNodePool.nodeCount` | `*int64` |  | yes |
| `aksNodePool.nodeLabels` | `map[string]string` |  | yes |
| `aksNodePool.nodeTaints` | `[]string` |  | yes |
| `aksNodePool.orchestratorVersion` | `*string` |  | yes |
| `aksNodePool.osDiskSizeGB` | `*int64` |  | yes |
| `aksNodePool.osDiskType` | `string` |  |  |
| `aksNodePool.osType` | `string` |  |  |
| `aksNodePool.vmSize` | `string` |  |  |
| `aksNodePool.vnetSubnetID` | `*string` |  | yes |
| `eksNodePool` | `*eks.NodeGroupConfig` |  |  |
| `eksNodePool.arm` | `*bool` |  | yes |
| `eksNodePool.desiredSize` | `*int64` |  | yes |
| `eksNodePool.diskSize` | `*int64` |  | yes |
| `eksNodePool.ec2SshKey` | `*string` |  | yes |
| `eksNodePool.gpu` | `*bool` |  | yes |
| `eksNodePool.imageId` | `*string` |  | yes |
| `eksNodePool.instanceType` | `*string` |  | yes |
| `eksNodePool.labels` | `map[string]string` |  |  |
| `eksNodePool.launchTemplate` | `*LaunchTemplateConfig` |  | yes |
| `eksNodePool.launchTemplate.id` | `*string` |  | yes |
| `eksNodePool.launchTemplate.name` | `*string` |  | yes |
| `eksNodePool.launchTemplate.version` | `*int64` |  | yes |
| `eksNodePool.maxSize` | `*int64` |  | yes |
| `eksNodePool.minSize` | `*int64` |  | yes |
| `eksNodePool.nodeRole` | `*string` |  | yes |
| `eksNodePool.nodegroupName` | `*string` |  | yes |
| `eksNodePool.requestSpotInstances` | `*bool` |  | yes |
| `eksNodePool.resourceTags` | `map[string]string` |  |  |
| `eksNodePool.spotInstanceTypes` | `[]string` |  |  |
| `eksNodePool.subnets` | `[]string` |  |  |
| `eksNodePool.tags` | `map[string]string` |  |  |
| `eksNodePool.userData` | `*string` |  | yes |
| `eksNodePool.version` | `*string` |  | yes |
| `gkeNodePool` | `*gke.NodePool` |  |  |
| `gkeNodePool.autoscaling` | `*Autoscaling` |  | yes |
| `gkeNodePool.autoscaling.enabled` | `bool` |  |  |
| `gkeNodePool.autoscaling.maxNodeCount` | `int64` |  |  |
| `gkeNodePool.autoscaling.minNodeCount` | `int64` |  |  |
| `gkeNodePool.config` | `*NodeConfig` |  | yes |
| `gkeNodePool.config.diskSizeGb` | `int64` |  |  |
| `gkeNodePool.config.diskType` | `string` |  |  |
| `gkeNodePool.config.imageType` | `string` |  |  |
| `gkeNodePool.config.labels` | `map[string]string` |  |  |
| `gkeNodePool.config.localSsdCount` | `int64` |  |  |
| `gkeNodePool.config.machineType` | `string` |  |  |
| `gkeNodePool.config.oauthScopes` | `[]string` |  |  |
| `gkeNodePool.config.preemptible` | `bool` |  |  |
| `gkeNodePool.config.tags` | `[]string` |  |  |
| `gkeNodePool.config.taints` | `[]NodeTaintConfig` |  |  |
| `gkeNodePool.initialNodeCount` | `*int64` |  | yes |
| `gkeNodePool.management` | `*NodePoolManagement` |  | yes |
| `gkeNodePool.management.autoRepair` | `bool` |  |  |
| `gkeNodePool.management.autoUpgrade` | `bool` |  |  |
| `gkeNodePool.maxPodsConstraint` | `*int64` |  | yes |
| `gkeNodePool.name` | `*string` |  | yes |
| `gkeNodePool.version` | `*string` |  | yes |
| `nodeProvider` | `string` |  |  |

## `scimInput`

Go type: `actions/kubeapi/scim.SCIMInput` · loaded by test packages: 1 (e.g. `validation/auth/scim`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `buildType` | `string` |  |  |

## `tenantRanchers`

Go type: `actions/hostedtenant.Config` · loaded by test packages: 1 (e.g. `validation/hostedtenant/rbac`)

| Field | Type | Default | omitempty |
|---|---|---|---|
| `clients` | `[]rancher.Config` |  |  |

## `activeDirectory`

Go type: `shepherd/clients/rancher/auth/activedirectory.Config` · loaded by test packages: 0

| Field | Type | Default | omitempty |
|---|---|---|---|
| `hostname` | `string` |  |  |
| `IP` | `string` |  |  |
| `port` | `int` | `389` |  |
| `serviceAccount` | `*ServiceAccount` |  |  |
| `serviceAccount.distinguishedName` | `string` |  |  |
| `serviceAccount.password` | `string` |  |  |
| `groups` | `*Groups` |  |  |
| `groups.searchBase` | `string` |  |  |
| `groups.objectClass` | `string` | `group` |  |
| `groups.nameAttribute` | `string` | `name` |  |
| `groups.searchAttribute` | `string` | `sAMAccountName` |  |
| `groups.searchFilter` | `string` |  |  |
| `groups.memberMappingAttribute` | `string` | `member` |  |
| `groups.memberUserAttribute` | `string` | `distinguishedName` |  |
| `groups.dnAttribute` | `string` | `distinguishedName` |  |
| `groups.nestedGroupMembershipEnabled` | `bool` | `true` |  |
| `users` | `*Users` |  |  |
| `users.admin` | `*User` |  |  |
| `users.admin.password` | `string` |  | yes |
| `users.admin.username` | `string` |  | yes |
| `users.searchBase` | `string` |  |  |
| `users.objectClass` | `string` | `user` |  |
| `users.usernameAttribute` | `string` | `name` |  |
| `users.loginAttribute` | `string` | `sAMAccountName` |  |
| `users.memberAttribute` | `string` | `memberOf` |  |
| `users.searchAttribute` | `string` | `sAMAccountName|sn|givenName` |  |
| `users.searchFilter` | `string` |  |  |
| `users.loginFilter` | `string` |  |  |
| `users.enabledAttribute` | `string` | `userAccountControl` |  |
| `users.disabledBitMask` | `int64` | `2` |  |
| `accessMode` | `string` | `unrestricted` |  |
| `tls` | `bool` | `false` |  |
| `startTLS` | `bool` | `false` |  |

## `clusters`

Go type: `actions/pipeline.Clusters` · loaded by test packages: 0

| Field | Type | Default | omitempty |
|---|---|---|---|
| `local` | `*RancherCluster` |  |  |
| `local.provider` | `string` |  |  |
| `local.kubernetesVersion` | `string` |  |  |
| `local.kubernetesVersionToUpgrade` | `string` |  |  |
| `local.image` | `string` |  |  |
| `local.cni` | `[]string` |  |  |
| `local.enabledFeatures` | `upgradeinput.Features` | `""` |  |
| `local.enabledFeatures.chart` | `*bool` | `false` |  |
| `local.enabledFeatures.ingress` | `*bool` | `false` |  |
| `local.tags` | `string` | `""` |  |
| `local.runFlag` | `string` | `""` |  |
| `local.sshUser` | `string` | `""` |  |
| `local.volumeType` | `string` | `""` |  |
| `rke1` | `RancherClusters` |  |  |
| `rke1.custom` | `[]RancherCluster` |  |  |
| `rke1.custom.provider` | `string` |  |  |
| `rke1.custom.kubernetesVersion` | `string` |  |  |
| `rke1.custom.kubernetesVersionToUpgrade` | `string` |  |  |
| `rke1.custom.image` | `string` |  |  |
| `rke1.custom.cni` | `[]string` |  |  |
| `rke1.custom.enabledFeatures` | `upgradeinput.Features` | `""` |  |
| `rke1.custom.tags` | `string` | `""` |  |
| `rke1.custom.runFlag` | `string` | `""` |  |
| `rke1.custom.sshUser` | `string` | `""` |  |
| `rke1.custom.volumeType` | `string` | `""` |  |
| `rke1.nodeProvider` | `[]RancherCluster` |  |  |
| `rke1.nodeProvider.provider` | `string` |  |  |
| `rke1.nodeProvider.kubernetesVersion` | `string` |  |  |
| `rke1.nodeProvider.kubernetesVersionToUpgrade` | `string` |  |  |
| `rke1.nodeProvider.image` | `string` |  |  |
| `rke1.nodeProvider.cni` | `[]string` |  |  |
| `rke1.nodeProvider.enabledFeatures` | `upgradeinput.Features` | `""` |  |
| `rke1.nodeProvider.tags` | `string` | `""` |  |
| `rke1.nodeProvider.runFlag` | `string` | `""` |  |
| `rke1.nodeProvider.sshUser` | `string` | `""` |  |
| `rke1.nodeProvider.volumeType` | `string` | `""` |  |
| `rke2` | `RancherClusters` |  |  |
| `rke2.custom` | `[]RancherCluster` |  |  |
| `rke2.custom.provider` | `string` |  |  |
| `rke2.custom.kubernetesVersion` | `string` |  |  |
| `rke2.custom.kubernetesVersionToUpgrade` | `string` |  |  |
| `rke2.custom.image` | `string` |  |  |
| `rke2.custom.cni` | `[]string` |  |  |
| `rke2.custom.enabledFeatures` | `upgradeinput.Features` | `""` |  |
| `rke2.custom.tags` | `string` | `""` |  |
| `rke2.custom.runFlag` | `string` | `""` |  |
| `rke2.custom.sshUser` | `string` | `""` |  |
| `rke2.custom.volumeType` | `string` | `""` |  |
| `rke2.nodeProvider` | `[]RancherCluster` |  |  |
| `rke2.nodeProvider.provider` | `string` |  |  |
| `rke2.nodeProvider.kubernetesVersion` | `string` |  |  |
| `rke2.nodeProvider.kubernetesVersionToUpgrade` | `string` |  |  |
| `rke2.nodeProvider.image` | `string` |  |  |
| `rke2.nodeProvider.cni` | `[]string` |  |  |
| `rke2.nodeProvider.enabledFeatures` | `upgradeinput.Features` | `""` |  |
| `rke2.nodeProvider.tags` | `string` | `""` |  |
| `rke2.nodeProvider.runFlag` | `string` | `""` |  |
| `rke2.nodeProvider.sshUser` | `string` | `""` |  |
| `rke2.nodeProvider.volumeType` | `string` | `""` |  |
| `k3s` | `RancherClusters` |  |  |
| `k3s.custom` | `[]RancherCluster` |  |  |
| `k3s.custom.provider` | `string` |  |  |
| `k3s.custom.kubernetesVersion` | `string` |  |  |
| `k3s.custom.kubernetesVersionToUpgrade` | `string` |  |  |
| `k3s.custom.image` | `string` |  |  |
| `k3s.custom.cni` | `[]string` |  |  |
| `k3s.custom.enabledFeatures` | `upgradeinput.Features` | `""` |  |
| `k3s.custom.tags` | `string` | `""` |  |
| `k3s.custom.runFlag` | `string` | `""` |  |
| `k3s.custom.sshUser` | `string` | `""` |  |
| `k3s.custom.volumeType` | `string` | `""` |  |
| `k3s.nodeProvider` | `[]RancherCluster` |  |  |
| `k3s.nodeProvider.provider` | `string` |  |  |
| `k3s.nodeProvider.kubernetesVersion` | `string` |  |  |
| `k3s.nodeProvider.kubernetesVersionToUpgrade` | `string` |  |  |
| `k3s.nodeProvider.image` | `string` |  |  |
| `k3s.nodeProvider.cni` | `[]string` |  |  |
| `k3s.nodeProvider.enabledFeatures` | `upgradeinput.Features` | `""` |  |
| `k3s.nodeProvider.tags` | `string` | `""` |  |
| `k3s.nodeProvider.runFlag` | `string` | `""` |  |
| `k3s.nodeProvider.sshUser` | `string` | `""` |  |
| `k3s.nodeProvider.volumeType` | `string` | `""` |  |
| `hosted` | `[]HostedCluster` |  |  |
| `hosted.provider` | `string` |  |  |
| `hosted.kubernetesVersion` | `string` |  |  |
| `hosted.kubernetesVersionToUpgrade` | `string` |  |  |
| `hosted.enabledFeatures` | `upgradeinput.Features` | `""` |  |
| `hosted.enabledFeatures.chart` | `*bool` | `false` |  |
| `hosted.enabledFeatures.ingress` | `*bool` | `false` |  |

## `flags`

Go type: `shepherd/pkg/environmentflag.Config` · loaded by test packages: 0

| Field | Type | Default | omitempty |
|---|---|---|---|
| `desiredflags` | `string` | `""` |  |

## `ha`

Go type: `actions/pipeline.HAConfig` · loaded by test packages: 0

| Field | Type | Default | omitempty |
|---|---|---|---|
| `host` | `string` |  |  |
| `chartVersion` | `string` |  |  |
| `chartVersionToUpgrade` | `string` |  |  |
| `imageTag` | `string` |  |  |
| `imageTagToUpgrade` | `string` |  |  |
| `certOption` | `string` |  |  |
| `insecure` | `*bool` | `true` |  |
| `cleanup` | `*bool` | `true` |  |
| `helmExtraSettings` | `string` |  |  |
| `helmExtraSettingsToUpgrade` | `string` |  |  |
| `helmURL` | `string` |  |  |
| `helmURLToUpgrade` | `string` |  |  |

## `k3d`

Go type: `shepherd/clients/k3d.Config` · loaded by test packages: 0

| Field | Type | Default | omitempty |
|---|---|---|---|
| `createTimeout` | `int` | `120s` |  |

## `openLDAP`

Go type: `shepherd/extensions/auth/openldap.Config` · loaded by test packages: 0

| Field | Type | Default | omitempty |
|---|---|---|---|
| `hostname` | `string` |  |  |
| `IP` | `string` |  |  |
| `serviceAccount` | `*ServiceAccount` |  |  |
| `serviceAccount.distinguishedName` | `string` |  |  |
| `serviceAccount.password` | `string` |  |  |
| `group` | `*Group` |  |  |
| `group.objectClass` | `string` |  |  |
| `group.memberMappingAttribute` | `string` |  |  |
| `group.nestedGroupMembershipEnabled` | `bool` |  | yes |
| `group.searchDirectGroupMemberships` | `bool` |  | yes |
| `users` | `*Users` |  |  |
| `users.admin` | `*User` |  |  |
| `users.admin.username` | `string` |  |  |
| `users.admin.password` | `string` |  |  |
| `users.searchBase` | `string` |  |  |
| `users.others` | `map[string]User` |  |  |
| `accessMode` | `string` | `unrestricted` |  |

## `openLDAP`

Go type: `shepherd/clients/rancher/generated/management/v3.LdapConfig` · loaded by test packages: 0

| Field | Type | Default | omitempty |
|---|---|---|---|
| `accessMode` | `string` |  | yes |
| `allowedPrincipalIds` | `[]string` |  | yes |
| `annotations` | `map[string]string` |  | yes |
| `certificate` | `string` |  | yes |
| `connectionTimeout` | `int64` |  | yes |
| `created` | `string` |  | yes |
| `creatorId` | `string` |  | yes |
| `displayName` | `string` |  | yes |
| `enabled` | `bool` |  | yes |
| `groupDNAttribute` | `string` |  | yes |
| `groupIDAttribute` | `string` |  | yes |
| `groupMemberMappingAttribute` | `string` |  | yes |
| `groupMemberUserAttribute` | `string` |  | yes |
| `groupNameAttribute` | `string` |  | yes |
| `groupObjectClass` | `string` |  | yes |
| `groupSearchAttribute` | `string` |  | yes |
| `groupSearchBase` | `string` |  | yes |
| `groupSearchFilter` | `string` |  | yes |
| `labels` | `map[string]string` |  | yes |
| `logoutAllSupported` | `bool` |  | yes |
| `name` | `string` |  | yes |
| `nestedGroupMembershipEnabled` | `bool` |  | yes |
| `ownerReferences` | `[]OwnerReference` |  | yes |
| `ownerReferences.apiVersion` | `string` |  | yes |
| `ownerReferences.blockOwnerDeletion` | `*bool` |  | yes |
| `ownerReferences.controller` | `*bool` |  | yes |
| `ownerReferences.kind` | `string` |  | yes |
| `ownerReferences.name` | `string` |  | yes |
| `ownerReferences.uid` | `string` |  | yes |
| `port` | `int64` |  | yes |
| `removed` | `string` |  | yes |
| `searchUsingServiceAccount` | `bool` |  | yes |
| `servers` | `[]string` |  | yes |
| `serviceAccountDistinguishedName` | `string` |  | yes |
| `serviceAccountPassword` | `string` |  | yes |
| `starttls` | `bool` |  | yes |
| `status` | `*AuthConfigStatus` |  | yes |
| `status.conditions` | `[]AuthConfigConditions` |  | yes |
| `status.conditions.lastTransitionTime` | `string` |  | yes |
| `status.conditions.lastUpdateTime` | `string` |  | yes |
| `status.conditions.message` | `string` |  | yes |
| `status.conditions.reason` | `string` |  | yes |
| `status.conditions.status` | `string` |  | yes |
| `status.conditions.type` | `string` |  | yes |
| `tls` | `bool` |  | yes |
| `type` | `string` |  | yes |
| `uuid` | `string` |  | yes |
| `userDisabledBitMask` | `int64` |  | yes |
| `userEnabledAttribute` | `string` |  | yes |
| `userIDAttribute` | `string` |  | yes |
| `userLoginAttribute` | `string` |  | yes |
| `userLoginFilter` | `string` |  | yes |
| `userMemberAttribute` | `string` |  | yes |
| `userNameAttribute` | `string` |  | yes |
| `userObjectClass` | `string` |  | yes |
| `userSearchAttribute` | `string` |  | yes |
| `userSearchBase` | `string` |  | yes |
| `userSearchFilter` | `string` |  | yes |

## `tfexec`

Go type: `shepherd/clients/tfexec.Config` · loaded by test packages: 0

| Field | Type | Default | omitempty |
|---|---|---|---|
| `workspaceName` | `string` |  |  |
| `workingDir` | `string` |  |  |
| `execPath` | `string` |  |  |
| `varFilePath` | `string` |  |  |
| `planFilePath` | `string` |  |  |
| `planOpts` | `*PlanOptions` |  |  |
| `planOpts.outDir` | `string` |  |  |
