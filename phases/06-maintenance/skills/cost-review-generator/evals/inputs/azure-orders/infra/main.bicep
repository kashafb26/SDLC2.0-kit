param location string = 'westeurope'

resource plan 'Microsoft.Web/serverfarms@2023-01-01' = {
  name: 'ord-plan'
  location: location
  sku: { name: 'EP3', tier: 'ElasticPremium' }
  properties: { maximumElasticWorkerCount: 20 }
}

resource fn 'Microsoft.Web/sites@2023-01-01' = {
  name: 'ord-api'
  location: location
  kind: 'functionapp'
  properties: {
    serverFarmId: plan.id
    siteConfig: { minimumElasticInstanceCount: 4, preWarmedInstanceCount: 4 }
  }
}

resource cosmos 'Microsoft.DocumentDB/databaseAccounts/sqlDatabases/containers@2023-04-15' = {
  name: 'ord-cosmos/orders-db/orders'
  properties: {
    resource: { id: 'orders', partitionKey: { paths: ['/customerId'], kind: 'Hash' } }
    options: { throughput: 40000 } // manual RU/s, sized for promotions
  }
}

resource storage 'Microsoft.Storage/storageAccounts@2023-01-01' = {
  name: 'ordexports'
  location: location
  sku: { name: 'Standard_RAGZRS' }
  kind: 'StorageV2'
  properties: { accessTier: 'Hot' }
  // no lifecycle management policy
}

resource logs 'Microsoft.OperationalInsights/workspaces@2022-10-01' = {
  name: 'ord-logs'
  location: location
  properties: { retentionInDays: 730, sku: { name: 'PerGB2018' } }
}

resource ai 'Microsoft.Insights/components@2020-02-02' = {
  name: 'ord-ai'
  location: location
  kind: 'web'
  properties: { Application_Type: 'web', WorkspaceResourceId: logs.id, SamplingPercentage: 100 }
}
